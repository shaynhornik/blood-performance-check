#!/usr/bin/env bash
# setup.sh: fetch pinned sources/corpora into ./work/, check hashes, build rivals and the
# vendor's Blood programs (anomalyco/blood-benchmarks @ 0e90979) with each Blood toolchain.
#
#   ./setup.sh SUITE [SUITE...]      suites: clbg lz4 zlib json image regex grep   (or: all)
#
# Safe to re-run: every download is hash-checked and skipped when present, every binary is
# skipped when it exists (FORCE=1 rebuilds binaries). Never uses sudo. At most 8 jobs.
# Does NOT time anything. It does load the machine (compiles, 1.4 GB of untar for grep):
# do not run it while a timed run is going.
#
# Environment knobs (all optional):
#   WORK=./work                       where everything goes
#   VENDOR=../../vendor/blood-benchmarks   checkout of anomalyco/blood-benchmarks (cloned if missing)
#   BLOOD_VERSIONS="0.0.19 0.0.22"    toolchains in ~/.blood/toolchains/v<ver>/blood
#   GREP_VERSIONS="0.0.19 0.0.21 0.0.22"   bgrep builds (vendor pins 0.0.21 for grep)
#   JOBS=8 (max 8)  BLOOD_JOBS=4      make -j / Blood compiler workers
#   CLANG=clang CLANGXX=clang++ GCC=gcc GXX=g++
#   KEEP_DB=1                         keep the per-package Blood databases (default: delete after build)
#   FORCE=1                           rebuild binaries even if present
#   SKIP_CORPUS=1                     (grep only) build binaries but do not fetch the 2.6 GB of corpora
set -uo pipefail

HERE=$(cd "$(dirname "$0")" && pwd)
WORK=${WORK:-$HERE/work}
VENDOR=${VENDOR:-$HERE/../../vendor/blood-benchmarks}
VENDOR_COMMIT=0e90979
BLOOD_VERSIONS=${BLOOD_VERSIONS-"0.0.19 0.0.22"}      # empty string = no Blood builds (C rivals only)
GREP_VERSIONS=${GREP_VERSIONS-"0.0.19 0.0.21 0.0.22"}
JOBS=${JOBS:-8}; [ "$JOBS" -gt 8 ] && JOBS=8
BLOOD_JOBS=${BLOOD_JOBS:-4}; [ "$BLOOD_JOBS" -gt 8 ] && BLOOD_JOBS=8
CLANG=${CLANG:-clang}; CLANGXX=${CLANGXX:-clang++}; GCC=${GCC:-gcc}; GXX=${GXX:-g++}
export PATH="$HOME/.cargo/bin:$PATH"

SRC=$WORK/src BIN=$WORK/bin CORP=$WORK/corpus DATA=$WORK/data DUMP=$WORK/dump WS=$WORK/ws DBS=$WORK/db META=$WORK/meta
LOG=$WORK/setup.log FAILS=$WORK/build-failures.txt
mkdir -p "$SRC" "$BIN" "$CORP" "$DATA" "$DUMP" "$WS" "$DBS" "$META"

log()  { printf '[%s] %s\n' "$(date +%H:%M:%S)" "$*" | tee -a "$LOG" >&2; }
fail() { printf '%s\n' "$*" >> "$FAILS"; log "FAILED: $*"; }
have() { command -v "$1" >/dev/null 2>&1; }
sha()  { sha256sum "$1" | awk '{print $1}'; }

# fetch URL DEST SHA256 : download if missing, always verify, abort the suite on mismatch
fetch() {
  local url=$1 dest=$2 want=$3
  mkdir -p "$(dirname "$dest")"
  if [ ! -f "$dest" ]; then
    log "download $url"
    curl -fsSL --retry 3 -o "$dest.part" "$url" || { rm -f "$dest.part"; log "download failed: $url"; return 1; }
    mv "$dest.part" "$dest"
  fi
  local got; got=$(sha "$dest")
  if [ "$got" != "$want" ]; then
    log "SHA-256 MISMATCH $dest: got $got want $want"; return 1
  fi
}

# ---------------------------------------------------------------- tools and metadata
CCS=()   # entries "name:cc:cxx"
have "$CLANG" && CCS+=("clang-18:$CLANG:$CLANGXX")
have "$GCC"   && CCS+=("gcc-13:$GCC:$GXX")
[ "${#CCS[@]}" -gt 0 ] || { echo "no C compiler found" >&2; exit 2; }
have "$CLANG" && case "$("$CLANG" --version | head -1)" in *"version 18."*) ;; *) log "WARN: clang is not 18.x: $("$CLANG" --version | head -1) (result keys are still named clang-18)";; esac
have "$GCC" && case "$("$GCC" --version | head -1)" in *" 13."*) ;; *) log "WARN: gcc is not 13.x";; esac
have "$CLANG" || log "WARN: no clang: only gcc-13 rival variants will be built"
LTO_LD=""; { have ld.lld || have lld; } && LTO_LD="-fuse-ld=lld"

blood_path() { local p="$HOME/.blood/toolchains/v$1/blood"; [ -x "$p" ] && echo "$p"; }

write_meta() {
  {
    echo "date: $(date -u +%FT%TZ)"; echo "uname: $(uname -a)"
    echo "cpu: $(grep -m1 'model name' /proc/cpuinfo | cut -d: -f2)"
    echo "vendor_repo: $VENDOR (wanted commit $VENDOR_COMMIT, have $(git -C "$VENDOR" rev-parse --short HEAD 2>/dev/null || echo unknown))"
    for c in "${CCS[@]}"; do IFS=: read -r n cc cxx <<<"$c"; echo "$n: $("$cc" --version | head -1)"; done
    have rustc && echo "rustc: $(rustc -V)"; have cargo && echo "cargo: $(cargo -V)"
    for v in $BLOOD_VERSIONS $GREP_VERSIONS; do b=$(blood_path "$v") && echo "blood $v: $("$b" --version 2>&1 | head -1)"; done | sort -u
    echo "ld.lld: $(have ld.lld && ld.lld --version | head -1 || echo none)"
  } > "$META/environment.txt"
}

ensure_vendor() {
  if [ ! -d "$VENDOR/benches" ]; then
    VENDOR=$SRC/blood-benchmarks
    if [ ! -d "$VENDOR/benches" ]; then
      log "cloning anomalyco/blood-benchmarks (read-only) @ $VENDOR_COMMIT"
      git clone -q https://github.com/anomalyco/blood-benchmarks "$VENDOR" || return 1
      git -C "$VENDOR" checkout -q "$VENDOR_COMMIT" || return 1
    fi
  fi
  VENDOR=$(cd "$VENDOR" && pwd)
  local have_c; have_c=$(git -C "$VENDOR" rev-parse --short HEAD 2>/dev/null || echo unknown)
  [ "$have_c" = "$VENDOR_COMMIT" ] || log "WARN: vendor repo is at $have_c, plan is written for $VENDOR_COMMIT"
}

# ---------------------------------------------------------------- Blood source trees
# tag -> sha256 of https://github.com/anomalyco/blood/archive/refs/tags/v<ver>.tar.gz
# (GitHub-generated archive; computed on 2026-12-24 by the plan author, the vendor pins tags, not hashes)
declare -A BLOOD_TGZ_SHA=(
  [0.0.19]=3e63ea13f5e72df13263e733975a7276aa9685b774a0806da41d4df758cc7859
  [0.0.21]=2cacf1e623235352eae8961b144e359e2839106c75a905e5bcf6b4227dfcd4ee
  [0.0.22]=ea5e116076cce0174282de8d9c7b2ba24ef6f4e2511085ef8c5291ae9c4f0fcb )
# commits the tags pointed at on 2026-12-24 (informational)
declare -A BLOOD_COMMIT=( [0.0.19]=2d107f137191b2c89b36998034017627a48fbf34 [0.0.21]=37743b769c9addf5c6ed0357caede6d6e8979992 [0.0.22]=0d07ddcf89721ce27cff19f8a346029fc0f28937 )

blood_src() {  # ver -> $SRC/blood-<ver> (std/, pkg/, apps/, bench/ ...)
  local v=$1 d=$SRC/blood-$1
  [ -f "$d/.extracted" ] && return 0
  fetch "https://github.com/anomalyco/blood/archive/refs/tags/v$v.tar.gz" "$SRC/blood-v$v.tar.gz" "${BLOOD_TGZ_SHA[$v]}" || return 1
  rm -rf "$d"; mkdir -p "$d"
  tar -xzf "$SRC/blood-v$v.tar.gz" -C "$d" --strip-components=1 || return 1
  echo "${BLOOD_COMMIT[$v]}" > "$d/.extracted"
}

cp_tree() { cp -al "$1" "$2" 2>/dev/null || cp -a "$1" "$2"; }   # hardlink copy when same filesystem

# Blood session helpers. Blood keeps one database per package, so every (suite, version, package)
# gets its own --db directory, as the vendor README does (blood --db DIR load . ; blood --db DIR build ...).
benv_lib()  { BENV=(env LC_ALL=C TZ=UTC BLOOD_CPU=x86-64-v3 BLOOD_STD_STORE=0 BLOOD_OBJ_CACHE=0 BLOOD_JOBS="$BLOOD_JOBS"); }
benv_clbg() { BENV=(env -u BLOOD_STD_STORE LC_ALL=C TZ=UTC BLOOD_CPU=x86-64-v3 BLOOD_OBJ_CACHE=0 BLOOD_JOBS="$BLOOD_JOBS"); }  # receipt: std-store unset
S_BIN="" S_DB="" S_WS="" S_TAG=""
blood_open() {  # tag ver ws loadflags...   (loadflags e.g. --stage-only)
  S_TAG=$1; local v=$2; S_WS=$3; shift 3
  S_BIN=$(blood_path "$v") || { log "SKIP $S_TAG: no toolchain at ~/.blood/toolchains/v$v/blood"; return 1; }
  S_DB=$DBS/$S_TAG; rm -rf "$S_DB"
  ( cd "$S_WS" && "${BENV[@]}" "$S_BIN" --db "$S_DB" load "$@" . ) >>"$LOG" 2>&1 || { fail "$S_TAG: blood load $*"; return 1; }
}
blood_b() {  # out entry [--frozen] [flags...]   (build one binary, skip if present)
  local out=$1 entry=$2; shift 2; local fz=()
  [ "${1:-}" = "--frozen" ] && { fz=(--frozen); shift; }
  if [ -x "$out" ] && [ -z "${FORCE:-}" ]; then log "keep $(basename "$out")"; return 0; fi
  mkdir -p "$(dirname "$out")"
  ( cd "$S_WS" && "${BENV[@]}" "$S_BIN" --db "$S_DB" "${fz[@]}" build --release "$@" "$entry" -o "$out" ) >>"$LOG" 2>&1 \
    && log "built $(basename "$out")" || { rm -f "$out"; fail "$S_TAG: build $(basename "$out") ($*)"; return 1; }
}
blood_close() { [ -n "${KEEP_DB:-}" ] || rm -rf "$S_DB"; }

zmm_check() { have objdump || return 0; local z; z=$(objdump -d "$1" | grep -c '%zmm' || true); [ "$z" -eq 0 ] || log "NOTE: $(basename "$1") has $z %zmm lines (vendor required 0)"; }

# C compile with fallback: cc_try NAME OUT ARGS...  (first try with LTO args in $LTOARGS, then without)
# ---------------------------------------------------------------- clbg-kernels
setup_clbg() {
  ensure_vendor || return 1
  local K=$VENDOR/benches/clbg-kernels kernels="binary-trees fannkuch-redux mandelbrot nbody spectral-norm"
  local o=$BIN/clbg; mkdir -p "$o"
  # C rivals, vendor flags from benches/clbg-kernels/BUILD.md (clang-23 there, clang-18 / gcc-13 here)
  for c in "${CCS[@]}"; do IFS=: read -r n cc cxx <<<"$c"
    local F="-O3 -march=x86-64-v3"
    cb() { [ -x "$2" ] && [ -z "${FORCE:-}" ] && return 0; "$cc" $F "${@:3}" "$1" -lm -o "$2" >>"$LOG" 2>&1 || fail "clbg C $2"; }
    cb "$K/nbody/c/main.c"          "$o/nbody-$n"
    cb "$K/nbody/c/main.c"          "$o/nbody-$n-nofma" -ffp-contract=off
    cb "$K/spectral-norm/c/main.c"  "$o/spectral-norm-$n"
    cb "$K/spectral-norm/c/main.c"  "$o/spectral-norm-$n-nofma" -ffp-contract=off
    cb "$K/fannkuch-redux/c/main.c" "$o/fannkuch-redux-$n"
    cb "$K/mandelbrot/c/main.c"     "$o/mandelbrot-$n-nofma" -ffp-contract=off
    cb "$K/binary-trees/c/main.c"   "$o/binary-trees-$n"
    [ -x "$o/bt-arena-$n" ] && [ -z "${FORCE:-}" ] || "$cc" $F "$K/binary-trees-arena/c_arena.c" -lm -o "$o/bt-arena-$n" >>"$LOG" 2>&1 || fail "clbg C bt-arena-$n"
  done
  # Blood
  benv_clbg
  for v in $BLOOD_VERSIONS; do
    for k in $kernels binary-trees-arena; do
      local ws=$WS/clbg-$v/$k; rm -rf "$ws"; mkdir -p "$ws"
      cp "$K/$k/main.blood" "$K/$k/package.blood" "$ws/"
      local entry out; entry="$(printf '%s' "$k" | tr '-' '_').main"
      out=$o/$k-blood-$v; [ "$k" = binary-trees-arena ] && out=$o/bt-arena-blood-$v
      blood_open "clbg-$v-$k" "$v" "$ws" || continue
      blood_b "$out" "$entry"
      blood_b "$out-thin" "$entry" --lto=thin
      blood_close
    done
  done
  # parity at the published N against the vendor's stdout SHA-256 (bench.toml); quick runs, not timed
  local P=$WORK/parity-clbg.txt; : > "$P"
  while read -r k N sum; do
    for b in "$o/$k"-*; do
      [ -x "$b" ] || continue
      local got; got=$("$b" "$N" 2>/dev/null | sha256sum | awk '{print $1}')
      [ "$got" = "$sum" ] && echo "PASS $(basename "$b")" >> "$P" || echo "DIFF $(basename "$b") got=$got" >> "$P"
    done
  done <<'EOF'
nbody 5000000 a209785651d3f855b56ffcac6bce1eda49dff67124f34418aedd4ddb91c384c8
spectral-norm 2500 f9d5b5e3eb7657cf1bbba4cc856651864df9cd9fd9a6be9b9bc5fcbb67150deb
fannkuch-redux 10 26f4debed9b9f8db7609e17f35756a3f72c1d85d40977a4377a1ef34ffc4d4c8
mandelbrot 4000 d7c903ec07c9bbbb7747b58cd1f174d7ba88b61ad172fb306288bd0fe9140a07
binary-trees 16 3b9e63e2b3523d282d08c35b889a2343c0ee7a24a2540ce6a41bc58f782cd7ff
EOF
  log "clbg parity: $(grep -c PASS "$P") PASS, $(grep -c DIFF "$P") DIFF (see $P; DIFF for *-nofma nbody/spectral and gcc is expected where C fuses)"
}

# ---------------------------------------------------------------- Silesia-12 (lz4, zlib)
declare -A SIL=(
 [dickens]=b24c37886142e11d0ee687db6ab06f936207aa7f2ea1fd1d9a36763c7a507e6a [mozilla]=657fc3764b0c75ac9de9623125705831ebbfbe08fed248df73bc2dc66e2a963b
 [mr]=68637ed52e3e4860174ed2dc0840ac77d5f1a60abbcb13770d5754e3774d53e6 [nci]=fc63a31770947b8c2062d3b19ca94c00485a232bb91b502021948fee983e1635
 [ooffice]=e7ee013880d34dd5208283d0d3d91b07f442e067454276095ded14f322a656eb [osdb]=60f027179302ca3ad87c58ac90b6be72ec23588aaa7a3b7fe8ecc0f11def3fa3
 [reymont]=0eac0114a3dfe6e2ee1f345a0f79d653cb26c3bc9f0ed79238af4933422b7578 [samba]=93ba07bc44d8267789c1d911992f40b089ffa2140b4a160fac11ccae9a40e7b2
 [sao]=c2d0ea2cc59d4c21b7fe43a71499342a00cbe530a1d5548770e91ecd6214adcc [webster]=6a68f69b26daf09f9dd84f7470368553194a0b294fcfa80f1604efb11143a383
 [x-ray]=7de9fce1405dc44ae5e6813ed21cd5751e761bd4265655a005d39b9685d1c9ad [xml]=0e82e54e695c1938e4193448022543845b33020c8be6bf3bf3ead2224903e08c )
SIL_ORDER="dickens mozilla mr nci ooffice osdb reymont samba sao webster x-ray xml"

silesia() {
  local d=$CORP/silesia ok=1
  for f in $SIL_ORDER; do [ -f "$d/$f" ] && [ "$(sha "$d/$f")" = "${SIL[$f]}" ] || ok=0; done
  [ $ok = 1 ] && return 0
  # The vendor gives no URL or hash for Silesia. This is the corpus author's mirror (Matt Mahoney);
  # the zip hash and per-file hashes were computed by the plan author, total 211,938,580 B = vendor's figure.
  fetch https://mattmahoney.net/dc/silesia.zip "$SRC/silesia.zip" 7d1dd71bfecda66a0ca30d863ed031809f67ecf12717a60fe72c1cc39e28434e || return 1
  mkdir -p "$d"
  python3 -I -c 'import sys,zipfile; zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])' "$SRC/silesia.zip" "$d" || return 1
  for f in $SIL_ORDER; do [ "$(sha "$d/$f")" = "${SIL[$f]}" ] || { log "Silesia file hash mismatch: $f"; return 1; }; done
  log "Silesia-12 ok (12 files, 211,938,580 B)"
}
silesia_files() { local f; for f in $SIL_ORDER; do printf '%s\n' "$CORP/silesia/$f"; done; }

# ---------------------------------------------------------------- lz4
setup_lz4() {
  ensure_vendor || return 1; silesia || return 1
  fetch https://github.com/lz4/lz4/releases/download/v1.10.0/lz4-1.10.0.tar.gz "$SRC/lz4-1.10.0.tar.gz" \
    537512904744b35e232912055ccf8ec66d768639ff3abe5788d90d792ec5f48b || return 1
  [ -f "$SRC/lz4-1.10.0/lib/lz4.c" ] || tar -xzf "$SRC/lz4-1.10.0.tar.gz" -C "$SRC" || return 1
  local L=$SRC/lz4-1.10.0/lib V=$VENDOR/benches/lz4 o=$BIN/lz4; mkdir -p "$o" "$DUMP/lz4"
  for c in "${CCS[@]}"; do IFS=: read -r n cc cxx <<<"$c"
    [ -x "$o/lz4-c-$n" ] && [ -z "${FORCE:-}" ] && continue
    "$cc" -O3 -march=x86-64-v3 -DNDEBUG -I"$L" "$V/c/main.c" "$L/lz4.c" "$L/lz4frame.c" "$L/lz4hc.c" "$L/xxhash.c" -o "$o/lz4-c-$n" >>"$LOG" 2>&1 \
      && zmm_check "$o/lz4-c-$n" || fail "lz4 C $n"
  done
  local ref=${CCS[0]%%:*}; mapfile -t FILES < <(silesia_files)
  [ -f "$DUMP/lz4/cb0.lz4b" ] || "$o/lz4-c-$ref" dump_c 1 "$DUMP/lz4" "${FILES[@]}" >>"$LOG" 2>&1 || { fail "lz4 dump_c"; return 1; }
  "$o/lz4-c-$ref" gen_linked 1 "$DUMP/lz4" "${FILES[@]}" >>"$LOG" 2>&1 || fail "lz4 gen_linked"
  benv_lib
  for v in $BLOOD_VERSIONS; do
    local ws=$WS/lz4-$v; rm -rf "$ws"; mkdir -p "$ws/pkg" "$ws/bench"
    blood_src "$v" || { fail "lz4: blood source $v"; continue; }
    cp_tree "$SRC/blood-$v/std" "$ws/std"; cp_tree "$SRC/blood-$v/pkg/lz4" "$ws/pkg/lz4"
    cp "$V/blood/package.blood" "$V/blood/main.blood" "$ws/bench/"
    printf 'Workspace { members: ["std", "pkg/lz4", "bench"] }\n' > "$ws/workspace.blood"
    blood_open "lz4-$v" "$v" "$ws" --stage-only || continue
    blood_b "$o/lz4-blood-$v" lz4bench.main --frozen && zmm_check "$o/lz4-blood-$v"
    blood_close
    # the vendor's cross-library checks (run.sh): Blood output must decode in C and vice versa
    local bb=$o/lz4-blood-$v; [ -x "$bb" ] || continue
    { "$bb" bc 1 "$DUMP/lz4" "${FILES[@]}" >/dev/null && "$o/lz4-c-$ref" verify_b 1 "$DUMP/lz4" "${FILES[@]}" \
      && "$bb" fc 1 "$DUMP/lz4" "${FILES[@]}" >/dev/null && "$o/lz4-c-$ref" verify_f 1 "$DUMP/lz4" "${FILES[@]}" \
      && "$bb" verify_lnk 1 "$DUMP/lz4" "${FILES[@]}"; } >>"$LOG" 2>&1 || fail "lz4 cross-verify blood-$v"
    local DB DC FB FC
    DB=$("$bb" bd_pre 1 "$DUMP/lz4" "${FILES[@]}" 2>/dev/null); DC=$("$o/lz4-c-$ref" bd_pre 1 "$DUMP/lz4" "${FILES[@]}" 2>/dev/null)
    FB=$("$bb" fd_pre 1 "$DUMP/lz4" "${FILES[@]}" 2>/dev/null); FC=$("$o/lz4-c-$ref" fd_pre 1 "$DUMP/lz4" "${FILES[@]}" 2>/dev/null)
    [ "$DB" = "$DC" ] && [ "$FB" = "$FC" ] && log "lz4 blood-$v parity ok (bd_pre: $DB)" || fail "lz4 blood-$v decode digest differs from C"
  done
}

# ---------------------------------------------------------------- zlib
setup_zlib() {
  ensure_vendor || return 1; silesia || return 1
  fetch https://github.com/ebiggers/libdeflate/releases/download/v1.27/libdeflate-1.27.tar.gz "$SRC/libdeflate-1.27.tar.gz" \
    fd87458fadf2cbac51d66762c81f41ed7c7a2bb42047f3c4e6cb74675bae9c72 || return 1
  local LD=$SRC/libdeflate-1.27 V=$VENDOR/benches/zlib o=$BIN/zlib; mkdir -p "$o" "$DUMP/zlib"
  [ -f "$LD/libdeflate.h" ] || tar -xzf "$SRC/libdeflate-1.27.tar.gz" -C "$SRC" || return 1
  # flags recorded in results/v0.0.17/zlib.json (AVX-512 / AVX-VNNI / VPCLMULQDQ kernels off; none of them exist on Zen 3 anyway)
  local DEFS="-DNDEBUG -DLIBDEFLATE_ASSEMBLER_DOES_NOT_SUPPORT_AVX512VNNI -DLIBDEFLATE_ASSEMBLER_DOES_NOT_SUPPORT_AVX_VNNI -DLIBDEFLATE_ASSEMBLER_DOES_NOT_SUPPORT_VPCLMULQDQ"
  for c in "${CCS[@]}"; do IFS=: read -r n cc cxx <<<"$c"
    [ -x "$o/zlib-libdeflate-$n" ] && [ -z "${FORCE:-}" ] && continue
    local ob=$WORK/obj/libdeflate-$n; rm -rf "$ob"; mkdir -p "$ob"
    ( cd "$LD" && for f in lib/*.c lib/x86/*.c; do
        "$cc" -O3 -march=x86-64-v3 $DEFS -I. -Ilib -Icommon -c "$f" -o "$ob/$(echo "$f" | tr / _).o" || exit 1
      done && ar rcs "$ob/libdeflate.a" "$ob"/*.o ) >>"$LOG" 2>&1 || { fail "libdeflate lib $n"; continue; }
    "$cc" -O3 -march=x86-64-v3 $DEFS -I"$LD" "$V/c/main.c" "$ob/libdeflate.a" -o "$o/zlib-libdeflate-$n" >>"$LOG" 2>&1 \
      && zmm_check "$o/zlib-libdeflate-$n" || fail "zlib driver $n"
  done
  local ref=${CCS[0]%%:*}; mapfile -t FILES < <(silesia_files)
  benv_lib
  for v in $BLOOD_VERSIONS; do
    local ws=$WS/zlib-$v; rm -rf "$ws"; mkdir -p "$ws/bench"
    blood_src "$v" || { fail "zlib: blood source $v"; continue; }
    cp_tree "$SRC/blood-$v/std" "$ws/std"; cp "$V/blood/package.blood" "$V/blood/main.blood" "$ws/bench/"
    printf 'Workspace { members: ["std", "bench"] }\n' > "$ws/workspace.blood"
    blood_open "zlib-$v" "$v" "$ws" --stage-only || continue
    blood_b "$o/zlib-blood-$v" zdriver.main --frozen && zmm_check "$o/zlib-blood-$v"
    blood_close
    local bb=$o/zlib-blood-$v ld=$o/zlib-libdeflate-$ref; [ -x "$bb" ] || continue
    # the vendor's checks (run.sh): Blood-compressed output must decode via libdeflate at L1/L6/L9
    for lvl in 1 6 9; do
      "$bb" zc 1 "$lvl" "$DUMP/zlib" "${FILES[@]}" 2> "$WORK/zlib-sizes-blood-$v-l$lvl.txt" >/dev/null
      "$ld" zc 1 "$lvl" "$DUMP/zlib" "${FILES[@]}" 2> "$WORK/zlib-sizes-libdeflate-l$lvl.txt" >/dev/null
      "$ld" vz 1 "$lvl" "$DUMP/zlib" "${FILES[@]}" >>"$LOG" 2>&1 || fail "zlib blood-$v L$lvl output does not round-trip"
    done
    "$ld" zc 1 6 "$DUMP/zlib" "${FILES[@]}" >/dev/null 2>&1   # leave libdeflate L6 files as the decompress input
    local DB DL; DB=$("$bb" zd 1 6 "$DUMP/zlib" "${FILES[@]}" 2>/dev/null); DL=$("$ld" zd 1 6 "$DUMP/zlib" "${FILES[@]}" 2>/dev/null)
    [ "$DB" = "$DL" ] && log "zlib blood-$v decode parity ok ($DB)" || fail "zlib blood-$v zd digest differs from libdeflate"
  done
  # make sure the dump holds libdeflate L6 output even if no Blood build exists
  [ -f "$DUMP/zlib/in0.zz" ] && [ -n "$(find "$DUMP/zlib" -name 'in0.zz' -newer "$o/zlib-libdeflate-$ref" 2>/dev/null)" ] || "$o/zlib-libdeflate-$ref" zc 1 6 "$DUMP/zlib" "${FILES[@]}" >/dev/null 2>&1
}

# ---------------------------------------------------------------- json
setup_json() {
  ensure_vendor || return 1
  local V=$VENDOR/benches/json d=$DATA/json s=$SRC/json-vendor o=$BIN/json; mkdir -p "$d" "$s" "$o"
  local CB=https://raw.githubusercontent.com/simdjson/simdjson-data/4197c425e857f0ec38e89822fdd0bd9ea21f4daf/jsonexamples
  fetch $CB/twitter.json      "$d/twitter.json"      30721e496a8d73cfc50658923c34eb2c0fbe15ee6835005e43ee624d8dedf200 || return 1
  fetch $CB/citm_catalog.json "$d/citm_catalog.json" a73e7a883f6ea8de113dff59702975e60119b4b58d451d518a929f31c92e2059 || return 1
  fetch $CB/canada.json       "$d/canada.json"       f83b3b354030d5dd58740c68ac4fecef64cb730a0d12a90362a7f23077f50d78 || return 1
  fetch $CB/gsoc-2018.json    "$d/gsoc-2018.json"    72f1ef4898d88049da856c2ab8f4ec3e2c968ce209b2bbfd16cef842eb2e185f || return 1
  fetch https://raw.githubusercontent.com/ibireme/yyjson/0.13.0/src/yyjson.h "$s/yyjson.h" ef803cda5c06b8962face6dfa39c3284b3bcf3e73f4d7317664690cc779679ca || return 1
  fetch https://raw.githubusercontent.com/ibireme/yyjson/0.13.0/src/yyjson.c "$s/yyjson.c" d2d58ef0a3b2267862dc363832c4f3185fd375aea933d5d3419d1a940d6ece2e || return 1
  fetch https://raw.githubusercontent.com/simdjson/simdjson/v5.4.1/singleheader/simdjson.h   "$s/simdjson.h"   c2bd73e053456b3095dfa583c599ae223c17a5c980932ba3ab9b2ff8ddf48560 || return 1
  fetch https://raw.githubusercontent.com/simdjson/simdjson/v5.4.1/singleheader/simdjson.cpp "$s/simdjson.cpp" f22871a7a0205bceb721620015e616bfad571f110f1b35e4bc1c65d459c55302 || return 1
  # rivals: vendor flags -flto=thin; fall back to no LTO when clang cannot link LTO objects here
  local cc cxx; if have "$CLANG"; then cc=$CLANG cxx=$CLANGXX; else cc=$GCC cxx=$GXX; log "WARN: json rivals built with gcc/g++ (no clang)"; fi
  if [ ! -x "$o/yyjson-bench" ] || [ -n "${FORCE:-}" ]; then
    "$cc" -O3 -march=x86-64-v3 -flto=thin $LTO_LD -I"$s" "$V/c/yyjson_bench.c" "$s/yyjson.c" -o "$o/yyjson-bench" >>"$LOG" 2>&1 \
    || "$cc" -O3 -march=x86-64-v3 -flto -I"$s" "$V/c/yyjson_bench.c" "$s/yyjson.c" -o "$o/yyjson-bench" >>"$LOG" 2>&1 \
    || { "$cc" -O3 -march=x86-64-v3 -I"$s" "$V/c/yyjson_bench.c" "$s/yyjson.c" -o "$o/yyjson-bench" >>"$LOG" 2>&1 && echo "yyjson built WITHOUT LTO" >> "$META/json-notes.txt" && log "NOTE: yyjson built without LTO"; } \
    || fail "json yyjson-bench"
  fi
  if [ ! -x "$o/simdjson-bench" ] || [ -n "${FORCE:-}" ]; then
    "$cxx" -O3 -march=x86-64-v3 -mpclmul -flto=thin $LTO_LD -std=c++17 -DSIMDJSON_EXCEPTIONS=0 -I"$s" "$V/cpp/simdjson_bench.cpp" "$s/simdjson.cpp" -o "$o/simdjson-bench" >>"$LOG" 2>&1 \
    || "$cxx" -O3 -march=x86-64-v3 -mpclmul -flto -std=c++17 -DSIMDJSON_EXCEPTIONS=0 -I"$s" "$V/cpp/simdjson_bench.cpp" "$s/simdjson.cpp" -o "$o/simdjson-bench" >>"$LOG" 2>&1 \
    || { "$cxx" -O3 -march=x86-64-v3 -mpclmul -std=c++17 -DSIMDJSON_EXCEPTIONS=0 -I"$s" "$V/cpp/simdjson_bench.cpp" "$s/simdjson.cpp" -o "$o/simdjson-bench" >>"$LOG" 2>&1 && echo "simdjson built WITHOUT LTO" >> "$META/json-notes.txt" && log "NOTE: simdjson built without LTO"; } \
    || fail "json simdjson-bench"
  fi
  [ -x "$o/simdjson-bench" ] && "$o/simdjson-bench" info 2>&1 | head -3 | tee -a "$LOG" >&2
  # Go rival (go-json) is not built: no Go on the desktop.
  benv_lib
  for v in $BLOOD_VERSIONS; do
    blood_src "$v" || { fail "json: blood source $v"; continue; }
    local B=$SRC/blood-$v ws=$WS/json-$v; rm -rf "$ws"; mkdir -p "$ws/jsonbench" "$ws/bench_json"
    [ "$(sha "$B/bench/jsonbench/schema.blood")" = 2b5842de0f51cc1f6b43e88e25d37d01658b12ed7a0c37807cd5ef61ce00e0fc ] \
      && [ "$(sha "$B/bench/jsonbench/codecs.blood")" = c7a175f801d979d6760e8e926ef14fa83063a68b78259d97374f82f9d0a0915d ] \
      || log "NOTE: jsonbench schema/codecs differ from the hashes in the v0.0.17 receipt at tag v$v"
    cp_tree "$B/std" "$ws/std"; cp "$B/bench/jsonbench/schema.blood" "$B/bench/jsonbench/codecs.blood" "$ws/jsonbench/"
    printf 'Package {\n    name: "jsonbench"\n    src: "."\n}\n' > "$ws/jsonbench/package.blood"
    cp "$V/blood/package.blood" "$V/blood/main.blood" "$ws/bench_json/"
    printf 'Workspace {\n    members: ["std", "jsonbench", "bench_json"]\n}\n' > "$ws/workspace.blood"
    blood_open "json-$v" "$v" "$ws" || continue
    blood_b "$o/blood-json-$v-rel"  bench_json.main && zmm_check "$o/blood-json-$v-rel"
    blood_b "$o/blood-json-$v-thin" bench_json.main --lto=thin
    blood_close
    for b in rel thin; do   # vendor's sanity pass: output must be the same with the allocator scrubber on
      [ -x "$o/blood-json-$v-$b" ] || continue
      local r g; r=$("$o/blood-json-$v-$b" dom "$d/twitter.json" 2 2>&1); g=$(BLOOD_RT_SCRUB=1 BLOOD_RT_NOCACHE=1 "$o/blood-json-$v-$b" dom "$d/twitter.json" 2 2>&1)
      [ "$r" = "$g" ] || fail "json blood-$v-$b scrub differs"
    done
  done
  # cross-arm parity (not timed): same counters from Blood and the C/C++ rivals
  for f in twitter.json canada.json; do
    for v in $BLOOD_VERSIONS; do
      [ -x "$o/blood-json-$v-thin" ] && [ -x "$o/yyjson-bench" ] || continue
      [ "$("$o/blood-json-$v-thin" dom "$d/$f" 1 2>&1 | sha256sum)" = "$("$o/yyjson-bench" dom-notrim "$d/$f" 1 2>&1 | sha256sum)" ] \
        && log "json parity ok blood-$v dom $f" || fail "json parity blood-$v dom $f differs from yyjson (v0.0.17 receipt predates key/str hashes: see PLAN)"
    done
  done
}

# ---------------------------------------------------------------- image (no -dev packages needed: .deb files unpacked with dpkg-deb -x, no root)
declare -a IMG_DEBS=(
 "pool/main/libp/libpng1.6/libpng-dev_1.6.43-5ubuntu0.7_amd64.deb db0d4bc0054ae0061524d009f75bd4409b10f596274f3a9aa07d5e3212812263"
 "pool/main/libp/libpng1.6/libpng16-16t64_1.6.43-5ubuntu0.7_amd64.deb 863d6abb089b2820ceba98e6b18f06eaacc55f9b05827001e7b4021a9a7b246c"
 "pool/main/libj/libjpeg-turbo/libjpeg-turbo8-dev_2.1.5-2ubuntu2_amd64.deb 839aec481a9f365c5f1a9e444975f4cc9e944843ff54a849b18161f5be9a963d"
 "pool/main/libj/libjpeg-turbo/libjpeg-turbo8_2.1.5-2ubuntu2_amd64.deb f68b5b23bc8a1688fb787d2aed7e2cdf895a73022f6a5025e183162dac4500b2"
 "pool/main/libw/libwebp/libwebp-dev_1.3.2-0.4build3_amd64.deb 7ba3a6f29d2656b89d5600322c959d6bc7841f1a88e1fa2770c60d639379effe"
 "pool/main/libw/libwebp/libwebp7_1.3.2-0.4build3_amd64.deb c86f6439f0bbc531f7199794654231f3b29327d6585958511b958795d51c2484"
 "pool/main/libw/libwebp/libsharpyuv-dev_1.3.2-0.4build3_amd64.deb 50fd7a62a400cecd8fb69839eb4713361ac5d7ad6d6dfdcd8d0e922823151952"
 "pool/main/libw/libwebp/libsharpyuv0_1.3.2-0.4build3_amd64.deb 4e1763494e5b9d34192313aa88e38201fc67b3f13ea96ca268d26401a3002791"
 "pool/main/z/zlib/zlib1g-dev_1.3.dfsg-3.1ubuntu2.3_amd64.deb 419902a649e1078f24596cdf31ced9c839519828790f59888056fcdcd58e8a28" )

setup_image() {
  ensure_vendor || return 1; have dpkg-deb || { fail "image: dpkg-deb missing"; return 1; }
  local V=$VENDOR/benches/image sr=$WORK/sysroot-image o=$BIN/image c=$CORP/image; mkdir -p "$sr" "$o" "$c"
  if [ ! -f "$sr/.done" ]; then
    for e in "${IMG_DEBS[@]}"; do read -r path h <<<"$e"
      fetch "http://archive.ubuntu.com/ubuntu/$path" "$SRC/debs/$(basename "$path")" "$h" || return 1
      dpkg-deb -x "$SRC/debs/$(basename "$path")" "$sr" || return 1
    done; touch "$sr/.done"
  fi
  local L=$sr/usr/lib/x86_64-linux-gnu
  local cc=$CLANG; have "$cc" || cc=$GCC   # vendor: clang -O3 -march=x86-64-v3 -DNDEBUG c/main.c -lpng -ljpeg -lwebp -lm
  if [ ! -x "$o/img-c" ] || [ -n "${FORCE:-}" ]; then
    "$cc" -O3 -march=x86-64-v3 -DNDEBUG -I"$sr/usr/include" -I"$sr/usr/include/x86_64-linux-gnu" -I"$sr/usr/include/libpng16" \
      "$V/c/main.c" -L"$L" -Wl,-rpath,"$L" -Wl,-rpath-link,"$L" -lpng -ljpeg -lwebp -lm -o "$o/img-c" >>"$LOG" 2>&1 \
      && zmm_check "$o/img-c" || { fail "image img-c"; return 1; }
  fi
  [ -f "$c/photo_4k.png" ] && [ -f "$c/photo_4k.rgba" ] && [ -f "$c/ui_4k_vp8l.webp" ] || "$o/img-c" gen "$c" >>"$LOG" 2>&1 || { fail "image corpus gen"; return 1; }
  ( cd "$c" && sha256sum * > "$META/image-corpus.sha256" )   # generated by the Ubuntu libraries themselves; record it
  benv_lib
  for v in $BLOOD_VERSIONS; do
    blood_src "$v" || { fail "image: blood source $v"; continue; }
    local B=$SRC/blood-$v ws=$WS/image-$v; rm -rf "$ws"; mkdir -p "$ws/pkg" "$ws/bench"
    cp_tree "$B/std" "$ws/std"; cp_tree "$B/pkg/image" "$ws/pkg/image"
    for dep in color abi verify; do [ -d "$B/pkg/$dep" ] && cp_tree "$B/pkg/$dep" "$ws/pkg/$dep"; done
    cp "$V/blood/package.blood" "$V/blood/main.blood" "$ws/bench/"
    printf 'Workspace { members: ["std", "pkg/**", "bench"] }\n' > "$ws/workspace.blood"
    blood_open "image-$v" "$v" "$ws" --stage-only || continue
    blood_b "$o/img-blood-$v" imgbench.main --frozen && zmm_check "$o/img-blood-$v"
    blood_close
    local bb=$o/img-blood-$v; [ -x "$bb" ] || continue
    # vendor's lossless decode parity: Blood and libpng/libwebp pixels identical (maxd=0)
    local fn bad=0 d=$DUMP/image; mkdir -p "$d"
    for fn in photo_4k.png ui_4k.png ui_4k_vp8l.webp; do
      "$bb" dec 1 "$d/$fn.b.rgba" "$c/$fn" >"$d/b.out" 2>/dev/null; "$o/img-c" dec 1 "$d/$fn.c.rgba" "$c/$fn" >"$d/c.out" 2>/dev/null
      cmp -s "$d/b.out" "$d/c.out" && "$o/img-c" diff "$d/$fn.b.rgba" "$d/$fn.c.rgba" | grep -q 'maxd=0 ' || { fail "image blood-$v lossless decode differs: $fn"; bad=1; }
    done
    for fn in photo_4k_420_q85.jpg photo_4k_444_q85.jpg photo_4k_vp8_q80.webp; do
      "$bb" dec_lossy 1 "$d/$fn.b.rgba" "$c/$fn" >/dev/null 2>&1; "$o/img-c" dec_lossy 1 "$d/$fn.c.rgba" "$c/$fn" >/dev/null 2>&1
      log "image blood-$v lossy $fn: $("$o/img-c" diff "$d/$fn.b.rgba" "$d/$fn.c.rgba" 2>&1)"
    done
    rm -f "$d"/*.rgba
    [ $bad = 0 ] && log "image blood-$v lossless decode parity ok"
  done
}

# ---------------------------------------------------------------- regex
setup_regex() {
  ensure_vendor || return 1
  local V=$VENDOR/benches/regex d=$DATA/regex o=$BIN/regex R=463d00f31887e84c38467805b9e3122c314b9521; mkdir -p "$d" "$o"
  fetch https://raw.githubusercontent.com/BurntSushi/rebar/$R/benchmarks/haystacks/opensubtitles/en-sampled.txt "$d/en-sampled.txt" 0d40805f6d02c8fe02bd75945b98911891f707e8ecb939e018446858065d76ea || return 1
  fetch https://raw.githubusercontent.com/BurntSushi/rebar/$R/benchmarks/haystacks/rust-src-tools-3b0d4813.txt "$d/rust-src-tools.txt" 7d43cc8dfd053b083b809bd7ce7d4a074f2fd24a6b7ec38908b3966f3324fa36 || return 1
  # PCRE2 10.50 static + JIT, vendor flags (clang -O3 -march=x86-64-v3)
  local cc=$CLANG; have "$cc" || cc=$GCC
  fetch https://github.com/PCRE2Project/pcre2/releases/download/pcre2-10.50/pcre2-10.50.tar.gz "$SRC/pcre2-10.50.tar.gz" 6b82c13aec938cc8187e31d067277160ebd2262524c3ecd2dbf392511d623e4d || return 1
  local PI=$SRC/pcre2-install-${cc##*/}
  if [ ! -f "$PI/lib/libpcre2-8.a" ]; then
    tar -xzf "$SRC/pcre2-10.50.tar.gz" -C "$SRC" && ( cd "$SRC/pcre2-10.50" && make distclean >/dev/null 2>&1; CC=$cc CFLAGS="-O3 -march=x86-64-v3" ./configure --prefix="$PI" \
      --disable-shared --enable-static --enable-pcre2-8 --disable-pcre2-16 --disable-pcre2-32 --enable-jit \
      --disable-pcre2grep-libz --disable-pcre2grep-libbz2 --disable-pcre2test-libedit --disable-pcre2test-libreadline \
      && make -j"$JOBS" && make install ) >>"$LOG" 2>&1 || { fail "pcre2 build"; }
  fi
  [ -f "$PI/lib/libpcre2-8.a" ] && { [ -x "$o/pcre2-rel" ] && [ -z "${FORCE:-}" ] || "$cc" -O3 -march=x86-64-v3 -I"$PI/include" "$V/pcre2/main.c" "$PI/lib/libpcre2-8.a" -o "$o/pcre2-rel" >>"$LOG" 2>&1 || fail "pcre2 harness"; }
  # Rust regex 1.13.2 (crates pinned by Cargo.lock; needs crates.io). Built in a copy so the vendor tree stays clean.
  if have cargo; then
    local rw=$WS/regex-rust; rm -rf "$rw"; mkdir -p "$rw"; cp -a "$V/rust/." "$rw/"
    if [ ! -x "$o/rust-rel" ] || [ ! -x "$o/rust-thin" ] || [ -n "${FORCE:-}" ]; then
      ( cd "$rw" && export CARGO_TARGET_DIR=$WORK/cargo-target-regex RUSTFLAGS="-C target-cpu=x86-64-v3" \
        && cargo build --release --locked -j"$JOBS" && cargo build --profile release-thin --locked -j"$JOBS" \
        && cp "$CARGO_TARGET_DIR/release/regex-bench-rust" "$o/rust-rel" && cp "$CARGO_TARGET_DIR/release-thin/regex-bench-rust" "$o/rust-thin" ) >>"$LOG" 2>&1 || fail "regex rust build"
      rm -rf "$WORK/cargo-target-regex"
    fi
  else fail "regex: cargo not found (PATH has ~/.cargo/bin?)"; fi
  # Go regexp pathological reference is not built (no Go).
  benv_lib
  for v in $BLOOD_VERSIONS; do
    blood_src "$v" || { fail "regex: blood source $v"; continue; }
    local B=$SRC/blood-$v ws=$WS/regex-$v; rm -rf "$ws"; mkdir -p "$ws/pkg" "$ws/regex_bench"
    cp_tree "$B/std" "$ws/std"; cp_tree "$B/pkg/regex" "$ws/pkg/regex"; cp_tree "$B/pkg/verify" "$ws/pkg/verify"
    cp "$V/blood/package.blood" "$V/blood/main.blood" "$ws/regex_bench/"
    printf 'Workspace {\n    members: ["std", "pkg/regex", "pkg/verify", "regex_bench"]\n}\n' > "$ws/workspace.blood"
    blood_open "regex-$v" "$v" "$ws" || continue
    blood_b "$o/blood-$v-rel"  regex_bench.main && zmm_check "$o/blood-$v-rel"
    blood_b "$o/blood-$v-thin" regex_bench.main --lto=thin
    blood_close
    [ -x "$o/blood-$v-rel" ] && [ -x "$o/rust-rel" ] && {
      for pat in Sherlock '\w+ing\b'; do
        [ "$("$o/blood-$v-rel" find_all "$pat" "$d/en-sampled.txt" 1 2>&1 | sha256sum)" = "$("$o/rust-rel" find_all "$pat" "$d/en-sampled.txt" 1 2>&1 | sha256sum)" ] \
          && log "regex parity ok blood-$v '$pat'" || fail "regex parity blood-$v '$pat' differs from rust"
      done; }
  done
}

# ---------------------------------------------------------------- grep (bgrep vs ripgrep 16.0.0). Vendor publishes no numbers for it.
setup_grep() {
  ensure_vendor || return 1
  local o=$BIN/grep d=$DATA/grep; mkdir -p "$o" "$d"
  fetch https://github.com/BurntSushi/ripgrep/releases/download/16.0.0/ripgrep-16.0.0-x86_64-unknown-linux-musl.tar.gz "$SRC/rg-musl.tar.gz" 54268ab4643c00a290a29b0086066d64b3f56236dd805ec64629a86f9bd29fd0 || return 1
  if [ ! -x "$o/rg-musl" ]; then
    local t=$SRC/rg-musl-x; rm -rf "$t"; mkdir -p "$t"; tar -xzf "$SRC/rg-musl.tar.gz" -C "$t" --strip-components=1 && cp "$t/rg" "$o/rg-musl" && chmod +x "$o/rg-musl"; rm -rf "$t"
  fi
  # rg-v3 / rg-native from crates.io, as the vendor's run.sh (cargo install ripgrep --version 16.0.0 --locked --features pcre2)
  if have cargo; then
    for pair in "rg-v3:x86-64-v3" "rg-native:native"; do
      local nm=${pair%%:*} cpu=${pair##*:}
      [ -x "$o/$nm" ] && [ -z "${FORCE:-}" ] && continue
      local root=$WORK/cargo-root-$nm
      ( export CARGO_TARGET_DIR=$WORK/cargo-target-rg RUSTC_WRAPPER="" RUSTFLAGS="-C target-cpu=$cpu"
        cargo install ripgrep --version 16.0.0 --locked --features pcre2 --root "$root" --force -j"$JOBS" \
        || { log "NOTE: pcre2 feature failed; building $nm WITHOUT pcre2 (no benchmark case uses -P)"; cargo install ripgrep --version 16.0.0 --locked --root "$root" --force -j"$JOBS"; } ) >>"$LOG" 2>&1 \
        && cp "$root/bin/rg" "$o/$nm" || fail "grep $nm build"
      rm -rf "$root" "$WORK/cargo-target-rg"
    done
  else fail "grep: cargo not found; only rg-musl available"; fi
  # bgrep from the matching tag, built the way the vendor's run.sh does (repo root workspace, --stage-only, --frozen)
  benv_lib
  for v in $GREP_VERSIONS; do
    blood_src "$v" || { fail "grep: blood source $v"; continue; }
    blood_open "grep-$v" "$v" "$SRC/blood-$v" --stage-only || continue
    blood_b "$o/bgrep-$v" bgrep.main --frozen
    blood_close
  done
  # corpora (2.6 GB on disk). Skipped with SKIP_CORPUS=1.
  [ -n "${SKIP_CORPUS:-}" ] && { log "SKIP_CORPUS=1: grep corpora not fetched"; return 0; }
  if [ ! -d "$d/linux-6.12" ]; then
    fetch https://cdn.kernel.org/pub/linux/kernel/v6.x/linux-6.12.tar.xz "$SRC/linux-6.12.tar.xz" b1a2562be56e42afb3f8489d4c2a7ac472ac23098f1ef1c1e40da601f54625eb || return 1
    tar -xJf "$SRC/linux-6.12.tar.xz" -C "$d" || return 1
    rm -f "$SRC/linux-6.12.tar.xz"
  fi
  local WANT=5631cfa8c1980c75ce5108161a515511255042789b1eb6a388b8c7ba47c98197
  if [ ! -f "$d/en.txt" ]; then   # first 1,000,000,000 bytes of the OPUS OpenSubtitles v2016 English file (about 300 MB of download, 2.9 GB file not fetched whole)
    log "streaming 1 GB of OpenSubtitles (about 300 MB download)"
    ( set +o pipefail; curl -fsSL --retry 3 https://object.pouta.csc.fi/OPUS-OpenSubtitles/v2016/mono/en.txt.gz | gzip -dc 2>/dev/null | head -c 1000000000 > "$d/en.txt.part" )
    [ "$(sha "$d/en.txt.part")" = "$WANT" ] || { log "en.txt hash mismatch"; return 1; }
    mv "$d/en.txt.part" "$d/en.txt"
  else [ "$(sha "$d/en.txt")" = "$WANT" ] || { log "en.txt hash mismatch"; return 1; }; fi
  [ -f "$d/en_100m.txt.gz" ] || { head -c 100000000 "$d/en.txt" | gzip -n -6 > "$d/en_100m.txt.gz.part" && mv "$d/en_100m.txt.gz.part" "$d/en_100m.txt.gz"; }
  # one quick parity probe (not timed): sorted output of two arms must match
  local a b; for v in $GREP_VERSIONS; do
    [ -x "$o/bgrep-$v" ] && [ -x "$o/rg-musl" ] || continue
    a=$(cd "$WORK" && LC_ALL=C BGREP_NO_CACHE=1 "$o/bgrep-$v" --no-config --color=never --no-heading -j1 -n -e PM_RESUME -- data/grep/linux-6.12 2>/dev/null | LC_ALL=C sort | sha256sum)
    b=$(cd "$WORK" && LC_ALL=C "$o/rg-musl" --no-config --color=never --no-heading -j1 -n -e PM_RESUME -- data/grep/linux-6.12 2>/dev/null | LC_ALL=C sort | sha256sum)
    [ "$a" = "$b" ] && log "grep parity ok bgrep-$v linux_01" || fail "grep parity bgrep-$v linux_01 differs from rg"
  done
}

# ---------------------------------------------------------------- main
usage() { sed -n '2,12p' "$0"; exit 2; }
[ "$#" -ge 1 ] || usage
SUITES=("$@"); [ "$1" = all ] && SUITES=(clbg lz4 zlib json image regex grep)
[ "$(df -Pk "$WORK" | awk 'NR==2{print $4}')" -gt 10000000 ] || log "WARN: less than 10 GB free under $WORK"
: > "$FAILS"
ensure_vendor || { log "cannot get vendor repo"; exit 2; }
write_meta
for s in "${SUITES[@]}"; do
  case "$s" in
    clbg|clbg-kernels) setup_clbg ;; lz4) setup_lz4 ;; zlib) setup_zlib ;; json) setup_json ;;
    image) setup_image ;; regex) setup_regex ;; grep) setup_grep ;;
    csv) log "csv: not prepared (see PLAN.md)";;
    *) log "unknown suite $s"; usage ;;
  esac || fail "suite $s stopped early"
  log "suite $s done"
done
if [ -s "$FAILS" ]; then echo; echo "=== build/check failures (details in $LOG) ==="; cat "$FAILS"; exit 3; fi
echo "all requested suites ready under $WORK"
