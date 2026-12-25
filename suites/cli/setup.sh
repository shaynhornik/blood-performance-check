#!/usr/bin/env bash
# setup.sh: rebuild the suite behind the Blood home page's "faster than ripgrep" headline
# (receipts results/v0.0.17/cli-suite.json and film-cli6.json in anomalyco/blood-benchmarks).
# Everything goes under ./work/ (git-ignored). Never uses sudo. Does NOT time anything.
#
#   ./setup.sh [STEP...]      steps: fetch corpus rivals blood check   (default: all, in that order)
#
#   fetch    download tarballs, crates and the Ubuntu ripgrep .deb (every file SHA-256 pinned)
#   corpus   generate cli-suite-corpus-v3 (+ 250k diff pair) and check every file against the receipts;
#            unpack the "compiler" source tree used by the source-code rows
#   rivals   ripgrep 14.1.0 (Ubuntu .deb), ripgrep 16.0.0 (cargo, several builds), jaq 3.2.0, sd 1.0.0,
#            checks the system tools against the binary hashes in the receipts
#   blood    bgrep bjq bawk bdiff bwc bsed bsort bdu bhash with every Blood version in BLOOD_VERSIONS
#   check    list versions, hashes and sizes; write work/meta/environment.txt
#
# Needs: bash, curl, python3, dpkg-deb, tar, clang (for Blood's C backend and jaq's mimalloc), cargo,
#        ~/.blood/toolchains/v0.0.19/blood and v0.0.22/blood (or set BLOOD_<ver> paths via BLOOD_DIR).
# Heavy: compiles ~45 min on 4 cores, about 3 GB peak disk (a Blood database of 0.7 GB per version is deleted
# after each build; KEEP_DB=1 keeps it). Do not run during a timed run on a shared machine.
#
# Knobs: WORK=./work  BLOOD_VERSIONS="0.0.19 0.0.22"  BLOOD_JOBS=3 (vendor default)  JOBS=4 (cargo -j)
#        FORCE=1 rebuild binaries  SKIP_NATIVE=1 skip the target-cpu=native ripgrep
set -uo pipefail

HERE=$(cd "$(dirname "$0")" && pwd)
WORK=${WORK:-$HERE/work}
BLOOD_VERSIONS=${BLOOD_VERSIONS-"0.0.19 0.0.22"}
BLOOD_JOBS=${BLOOD_JOBS:-3}
JOBS=${JOBS:-4}
BLOOD_DIR=${BLOOD_DIR:-$HOME/.blood/toolchains}
export PATH="$HOME/.cargo/bin:$PATH"

SRC=$WORK/src BIN=$WORK/bin CORP=$WORK/corpus META=$WORK/meta DBS=$WORK/db
mkdir -p "$SRC" "$BIN/rival" "$META" "$DBS"
LOG=$WORK/setup.log FAILS=$WORK/build-failures.txt
log()  { printf '[%s] %s\n' "$(date +%H:%M:%S)" "$*" | tee -a "$LOG" >&2; }
fail() { printf '%s\n' "$*" >> "$FAILS"; log "FAILED: $*"; }
have() { command -v "$1" >/dev/null 2>&1; }
sha()  { sha256sum "$1" | awk '{print $1}'; }

fetch() {   # URL DEST SHA256: download if missing, always verify
  local url=$1 dest=$2 want=$3
  if [ ! -f "$dest" ]; then
    log "download $url"
    curl -fsSL --retry 3 -o "$dest.part" "$url" || { rm -f "$dest.part"; log "download failed: $url"; return 1; }
    mv "$dest.part" "$dest"
  fi
  local got; got=$(sha "$dest")
  [ "$got" = "$want" ] || { log "SHA-256 MISMATCH $dest: got $got want $want"; return 1; }
}

# ---- pinned downloads (hashes computed 2026-12-24 by the plan author unless a receipt gives them)
declare -A BLOOD_TGZ=( [0.0.19]=3e63ea13f5e72df13263e733975a7276aa9685b774a0806da41d4df758cc7859
                       [0.0.21]=2cacf1e623235352eae8961b144e359e2839106c75a905e5bcf6b4227dfcd4ee
                       [0.0.22]=ea5e116076cce0174282de8d9c7b2ba24ef6f4e2511085ef8c5291ae9c4f0fcb )
RG14_DEB=ripgrep_14.1.0-1_amd64.deb
RG14_DEB_SHA=c5ae63c7bee915b1cfc9f0bd07c55b4ce7f2bcd1133cba4da56719aac26101a4
RG14_BIN_SHA=be2fbcdd985161603bfa268c7647eec670b9e94374f0e972da708d7de670a8fb   # = receipts' rg-14.1.0 binary
RG16_CRATE=bc0622e53bb9c097500ebbd2db7f00e4ec332cd1a2432cad3f127ee21655f41b
JAQ_CRATE=6524de4a0df440def57d2dc0719d36922b3852c5455b6040daa90e2b2e67189a
SD_CRATE=70613c41881ca1e5b69e6bb110f2ac499739c03a151b00e41e16090974b826a8
RG16_MUSL_SHA=54268ab4643c00a290a29b0086066d64b3f56236dd805ec64629a86f9bd29fd0   # upstream release tarball

step_fetch() {
  local ok=0
  for v in $BLOOD_VERSIONS; do
    fetch "https://github.com/anomalyco/blood/archive/refs/tags/v$v.tar.gz" "$SRC/blood-v$v.tar.gz" "${BLOOD_TGZ[$v]}" || ok=1
  done
  fetch "http://archive.ubuntu.com/ubuntu/pool/universe/r/rust-ripgrep/$RG14_DEB" "$SRC/$RG14_DEB" $RG14_DEB_SHA || ok=1
  fetch https://static.crates.io/crates/ripgrep/ripgrep-16.0.0.crate "$SRC/ripgrep-16.0.0.crate" $RG16_CRATE || ok=1
  fetch https://static.crates.io/crates/jaq/jaq-3.2.0.crate "$SRC/jaq-3.2.0.crate" $JAQ_CRATE || ok=1
  fetch https://static.crates.io/crates/sd/sd-1.0.0.crate "$SRC/sd-1.0.0.crate" $SD_CRATE || ok=1
  fetch https://github.com/BurntSushi/ripgrep/releases/download/16.0.0/ripgrep-16.0.0-x86_64-unknown-linux-musl.tar.gz "$SRC/rg-16.0.0-musl.tar.gz" $RG16_MUSL_SHA || ok=1
  return $ok
}

# ---------------------------------------------------------------- corpus
# receipts: cli-suite.json "corpus" (8 files + tree names) and film-cli6.json (old250k/new250k)
CORPUS_SUMS='5cd8bb327d8124c941add4ff761722957628528ea7ac02b142b62b2ff62663a4  log50m.txt
ca25d73500cfdbb3433aba9c949a497a42019a85e24788ba2d73484ad4b5a446  events.ndjson
5953804a64bacc258fb5e09f4c6d46663cb25acbdb90eca970b05aaf0f0a4edc  array15m.json
104747f84fcbf0f2d9f101d50854434ea1bf41c8648735b8bb92fba322ac0a65  rows500k.tsv
d0565c2f1b9249744de82701b86a6b3f8fc1de308350d3186e437b1590da1588  rows500k.csv
20d1d9b37b16be28f2b487c50b959d98f56b60969bf33f1271d82dc19834556a  old50k.txt
d92e4b2191c2abbd91c736d9dbee3b2e60cc6cd08ccdea8c6618e4c05cedecb1  new50k.txt
1b0aad54b5f8df18a98a37d111240d62f9b836d48d5cc57d6374edc963ec0522  nums500k.txt
93dde8f6c2b9cbcc031b3dd26a4960317f1a94e9fa1fd20911c17bd653b31090  old250k.txt
e0fa1de4dd62d79fd14091f8c67553926c7df34072f53741893ed0696d63d7e6  new250k.txt'
TREE_NAMES_SHA=5457079e17fd4337223bab4da202b6309663d9680e91a705afcc7aac8115fbe3

corpus_check() {
  ( cd "$CORP" && printf '%s\n' "$CORPUS_SUMS" | sha256sum -c --quiet - ) >>"$LOG" 2>&1 || return 1
  local n names; n=$(find "$CORP/tree" -type f | wc -l)
  names=$(cd "$CORP" && find tree -type f | LC_ALL=C sort | sha256sum | awk '{print $1}')
  [ "$n" = 10000 ] && [ "$names" = $TREE_NAMES_SHA ]
}

step_corpus() {
  have python3 || { fail "corpus: python3 missing"; return 1; }
  if ! corpus_check 2>/dev/null; then
    rm -rf "$CORP"; mkdir -p "$CORP"
    log "generating corpus (about 10 s)"
    python3 -I "$HERE/gen_corpus.py" "$CORP" || { fail "corpus generation"; return 1; }
  fi
  corpus_check && log "corpus ok: 10 files and the 10,000-file tree match the receipts' SHA-256" \
    || { fail "corpus does not match the receipts (see $LOG)"; return 1; }
  # the "compiler" source tree of the source-code rows: the receipts' tree is Blood v0.0.17's compiler/ (2,016
  # files, 68,272,324 B; not public). Closest public thing: compiler/ of the v0.0.19 tag.
  if [ ! -f "$WORK/compiler/.extracted" ]; then
    [ -f "$SRC/blood-v0.0.19.tar.gz" ] || fetch "https://github.com/anomalyco/blood/archive/refs/tags/v0.0.19.tar.gz" "$SRC/blood-v0.0.19.tar.gz" "${BLOOD_TGZ[0.0.19]}" || return 1
    rm -rf "$WORK/compiler"; mkdir -p "$WORK/compiler"
    tar -xzf "$SRC/blood-v0.0.19.tar.gz" -C "$WORK/compiler" --strip-components=1 --wildcards '*/compiler/*' \
      || { fail "compiler tree extract"; return 1; }
    # the archive holds <top>/compiler/...; --strip-components=1 left compiler/ inside: lift it
    mv "$WORK/compiler/compiler"/* "$WORK/compiler/" && rmdir "$WORK/compiler/compiler"
    touch "$WORK/compiler/.extracted"
  fi
  local files bytes
  files=$(find "$WORK/compiler" -type f ! -name .extracted | wc -l); bytes=$(find "$WORK/compiler" -type f ! -name .extracted -printf '%s\n' | awk '{s+=$1} END{print s}')
  log "compiler tree (Blood v0.0.19 compiler/): $files files, $bytes bytes (receipt, v0.0.17: 2016 files, 68272324 bytes)"
  echo "compiler tree: $files files, $bytes bytes" > "$META/compiler-tree.txt"
  mkdir -p "$WORK/tools"; cp "$HERE"/tools/* "$WORK/tools/"; chmod +x "$WORK"/tools/*
}

# ---------------------------------------------------------------- rivals
# system binaries as they were in the receipts (sha256 of the binary, Ubuntu 24.04.5)
SYS_SUMS='grep 20a35a4c18f2fe9e6305c1cbf866b9c0fcc3f957132ae66028c99ec353bb0a80
sed 23f70dd6496d75419823039e1cebf95a2fd0508c6dfec72ac2352f7e08391dd5
sort 0052ad741146f4c344e61a9606b37209df7113ae9d569c620d1640e176d982d3
diff 0c153b6b0a4270d47b0282651202c2fe34d6d8895f478aa383c34a8867c26b04
mawk 3850bf893d3f4f8ec462c8b59d6d66fdbbe8ddc0715b3d404d9cc574526b781c
gawk 9150b42e78b22231bd83131e1db2530a7a7fa0677e189ac7c5cc1520c42c9e88
jq 59cfd58d7e470b103aede0e7589cfea929e45ee27f5471f08aa9676ac7bfc566
git eb54b535467e0975c1284d4c4d08eea779aeb248a5d34b02e2ee171382e22201
wc 9005273a966c875547a4317288bdd92e7b2aa49ad86bc9978121242106405e6b
du 872ef616defa9ecfc93c50a8da5d6144b4dfc93378882ad82198369433bd16c1
sha256sum 4d2db56c867e5324e0084c9e897f6360d37517de77ac96f2bd31494223d69a60'

cargo_build() {  # NAME CRATE_DIR OUT RUSTFLAGS [cargo args...]
  local name=$1 dir=$2 out=$3 rf=$4; shift 4
  [ -x "$out" ] && [ -z "${FORCE:-}" ] && { log "keep $(basename "$out")"; return 0; }
  local root=$WORK/cargo-root-$name
  ( export CARGO_HOME=$WORK/cargo-home CARGO_TARGET_DIR=$WORK/cargo-target-$name RUSTFLAGS="$rf" RUSTC_WRAPPER="" CC=${CC:-clang}
    cd "$dir" && nice cargo install --path . --locked --root "$root" --force -j"$JOBS" "$@" ) >>"$LOG" 2>&1 \
    && cp "$root"/bin/* "$out" \
    && log "built $(basename "$out") ($rf $*)" || fail "cargo build $name"
  rm -rf "$root" "$WORK/cargo-target-$name"
}

step_rivals() {
  have dpkg-deb && have cargo || { fail "rivals: need dpkg-deb and cargo"; return 1; }
  local o=$BIN/rival
  # ripgrep 14.1.0: Ubuntu 24.04 package rust-ripgrep (same binary the receipts used: sha be2fbcdd...)
  if [ ! -x "$o/rg-14.1.0" ]; then
    rm -rf "$SRC/rg14-x"; mkdir -p "$SRC/rg14-x"; dpkg-deb -x "$SRC/$RG14_DEB" "$SRC/rg14-x" || { fail "rg 14 deb"; return 1; }
    cp "$SRC/rg14-x/usr/bin/rg" "$o/rg-14.1.0"
  fi
  [ "$(sha "$o/rg-14.1.0")" = $RG14_BIN_SHA ] && log "rg-14.1.0: identical to the receipts' binary" || log "WARN rg-14.1.0 differs from the receipts' binary"
  # upstream release build of 16.0.0 (static musl, fat LTO); an extra, the receipts did not use it
  if [ ! -x "$o/rg-16.0.0-musl" ]; then
    rm -rf "$SRC/rg16m-x"; mkdir -p "$SRC/rg16m-x"; tar -xzf "$SRC/rg-16.0.0-musl.tar.gz" -C "$SRC/rg16m-x" --strip-components=1 && cp "$SRC/rg16m-x/rg" "$o/rg-16.0.0-musl"
  fi
  # crates, unpacked once
  for c in ripgrep-16.0.0 jaq-3.2.0 sd-1.0.0; do
    [ -f "$SRC/crate-$c/Cargo.toml" ] || { mkdir -p "$SRC/crate-$c"; tar -xzf "$SRC/$c.crate" -C "$SRC/crate-$c" --strip-components=1 || fail "unpack $c"; }
  done
  # film-cli6 receipt: rustc 1.100.1, RUSTFLAGS "-C target-cpu=x86-64-v3", cargo install (default release profile of the
  # crate: ripgrep's is opt 3, debug=1, thin of nothing: no LTO, 16 codegen units; the 31,095,672-byte binary is not stripped)
  local V3="-C target-cpu=x86-64-v3"
  cargo_build rg16 "$SRC/crate-ripgrep-16.0.0" "$o/rg-16.0.0" "$V3"
  # extras: ripgrep's own release recipe (profile release-lto: fat LTO, 1 codegen unit, panic=abort)
  cargo_build rg16lto "$SRC/crate-ripgrep-16.0.0" "$o/rg-16.0.0-lto" "$V3" --profile release-lto
  [ -n "${SKIP_NATIVE:-}" ] || cargo_build rg16nat "$SRC/crate-ripgrep-16.0.0" "$o/rg-16.0.0-lto-native" "-C target-cpu=native" --profile release-lto
  cargo_build jaq "$SRC/crate-jaq-3.2.0" "$o/jaq-3.2.0" "$V3"
  cargo_build sd "$SRC/crate-sd-1.0.0" "$o/sd-1.0.0" "$V3"
  # system tools versus the receipts
  : > "$META/system-tools.txt"
  while read -r t want; do
    local p; p=$(command -v -p "$t" || true)
    if [ -z "$p" ]; then echo "$t: MISSING" >> "$META/system-tools.txt"; fail "system tool missing: $t"; continue; fi
    local got; got=$(sha "$p"); local v; v=$("$p" --version 2>&1 | head -1)
    if [ "$got" = "$want" ]; then echo "$t: $p identical to the receipt's binary ($v)" >> "$META/system-tools.txt"
    else echo "$t: $p DIFFERS from the receipt's binary ($v) sha $got" >> "$META/system-tools.txt"; fi
  done <<<"$SYS_SUMS"
  log "system tools: $(grep -c identical "$META/system-tools.txt") identical to the receipts, $(grep -c -E 'DIFFERS|MISSING' "$META/system-tools.txt") different or missing (see $META/system-tools.txt)"
}

# ---------------------------------------------------------------- Blood tools
# apps/<dir>/<dir>.main (bawk is apps/bawk2/bawk2.main), built from the repo root as the vendor's runner does:
#   LC_ALL=C BLOOD_CPU=x86-64-v3 BLOOD_STD_STORE=0 BLOOD_JOBS=3 blood build <app>.main -o <out>
# The runner passes no --release and no --lto (checked: `blood build` and `blood build --release` give byte-identical
# bgrep at v0.0.22). Receipt film-cli6 states "--release". No receipt mentions LTO, so none is used.
TOOLS="bgrep:bgrep bjq:bjq bawk:bawk2 bdiff:bdiff bwc:bwc bsed:bsed bsort:bsort bdu:bdu bhash:bhash"
step_blood() {
  for v in $BLOOD_VERSIONS; do
    local b=$BLOOD_DIR/v$v/blood o=$BIN/blood-$v
    [ -x "$b" ] || { fail "blood $v: no toolchain at $b"; continue; }
    local need=0; for t in $TOOLS; do [ -x "$o/${t%%:*}" ] && [ -z "${FORCE:-}" ] || need=1; done
    [ $need = 0 ] && { log "blood-$v: all tools present"; continue; }
    local d=$SRC/blood-$v; mkdir -p "$o"
    if [ ! -f "$d/.extracted" ]; then
      rm -rf "$d"; mkdir -p "$d"; tar -xzf "$SRC/blood-v$v.tar.gz" -C "$d" --strip-components=1 || { fail "extract blood $v"; continue; }; touch "$d/.extracted"
    fi
    local db=$DBS/$v; rm -rf "$db"
    local E=(env LC_ALL=C TZ=UTC BLOOD_CPU=x86-64-v3 BLOOD_STD_STORE=0 BLOOD_JOBS="$BLOOD_JOBS")
    ( cd "$d" && "${E[@]}" nice "$b" --db "$db" load --stage-only . ) >>"$LOG" 2>&1 || { fail "blood $v: load"; continue; }
    for t in $TOOLS; do
      local name=${t%%:*} app=${t##*:}
      [ -x "$o/$name" ] && [ -z "${FORCE:-}" ] && continue
      ( cd "$d" && "${E[@]}" nice "$b" --db "$db" --frozen build "$app.main" -o "$o/$name" ) >>"$LOG" 2>&1 \
        && log "built blood-$v/$name ($("$o/$name" --version 2>&1 | head -1))" || { rm -f "$o/$name"; fail "blood $v: build $name"; }
    done
    [ -n "${KEEP_DB:-}" ] || rm -rf "$db"
    rm -rf "$d"/.blood 2>/dev/null
  done
}

# ---------------------------------------------------------------- check / metadata
step_check() {
  {
    echo "date: $(date -u +%FT%TZ)"; echo "uname: $(uname -a)"
    echo "cpu: $(grep -m1 'model name' /proc/cpuinfo | cut -d: -f2)"
    echo "nproc: $(nproc)"; have clang && echo "clang: $(clang --version | head -1)"
    have cargo && echo "cargo: $(cargo -V)"; have rustc && echo "rustc: $(rustc -V)"
    for v in $BLOOD_VERSIONS; do echo "blood $v: $("$BLOOD_DIR/v$v/blood" --version 2>&1 | head -1)"; done
    echo "--- binaries (bytes, sha256)"
    for f in "$BIN"/blood-*/* "$BIN"/rival/*; do [ -x "$f" ] && echo "$(stat -c %s "$f") $(sha "$f") ${f#$WORK/}  $("$f" --version 2>&1 | head -1)"; done
    echo "--- system tools vs receipts"; cat "$META/system-tools.txt" 2>/dev/null
    echo "--- compiler tree"; cat "$META/compiler-tree.txt" 2>/dev/null
  } > "$META/environment.txt"
  cat "$META/environment.txt"
  [ -s "$FAILS" ] && { echo "FAILURES:"; cat "$FAILS"; return 1; }; return 0
}

[ "$#" -ge 1 ] || set -- fetch corpus rivals blood check
for s in "$@"; do
  case "$s" in
    fetch) step_fetch ;; corpus) step_corpus ;; rivals) step_rivals ;; blood) step_blood ;; check) step_check ;;
    all) step_fetch; step_corpus; step_rivals; step_blood; step_check ;;
    *) echo "unknown step $s" >&2; exit 2 ;;
  esac
done
