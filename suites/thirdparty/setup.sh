#!/bin/bash
# setup.sh ITEM [ITEM...]   -- run later on the desktop, from this folder. Re-runnable. Never sudo.
# Items: check pixels langbench wasm wasm-clang node bhexyl btree bloodlab receipts all
# Everything lands in ./work/<item>/. Network use is listed in PLAN.md; every download is pinned
# by commit or SHA-256. No pipe from curl to a shell. At most 8 jobs. Does not time anything.
# Each build step is attempted separately; failures are logged to work/<item>/BUILD_LOG and the
# script goes on (a Blood version that does not compile the code is a result, not an error).
set -uo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); W=$HERE/work; T=$HERE/tools
JOBS=${JOBS:-8}; [ "$JOBS" -gt 8 ] && JOBS=8
VERS=${BLOOD_VERSIONS:-"0.0.19 0.0.22"}          # add 0.0.21 where an item pins it (langbench, bloodlab)
CB=$HOME/.cargo/bin; RUSTC=$CB/rustc; CARGO=$CB/cargo; RUSTUP=$CB/rustup
export PATH="$CB:$PATH" LC_ALL=C CARGO_BUILD_JOBS=$JOBS
bl() { echo "$HOME/.blood/toolchains/v$1/blood"; }
log() { echo "[$(date +%T)] $*" | tee -a "$W/${ITEM:-setup}.log"; }
mkdir -p "$W/bin"
for v in 0.0.19 0.0.21 0.0.22; do
  if [ -x "$(bl $v)" ]; then mkdir -p "$W/bin/blood-$v"; ln -sfn "$(bl $v)" "$W/bin/blood-$v/blood"; fi
done

fetch_git() {  # NAME URL SHA DIR : shallow fetch of one pinned commit, verified
  local url=$2 sha=$3 dir=$4
  if [ -d "$dir/.git" ] && [ "$(git -C "$dir" rev-parse HEAD 2>/dev/null)" = "$sha" ]; then return 0; fi
  rm -rf "$dir"; mkdir -p "$dir"; git -C "$dir" init -q
  git -C "$dir" remote add origin "$url"
  git -C "$dir" fetch -q --depth 1 origin "$sha" && git -C "$dir" checkout -q FETCH_HEAD
  [ "$(git -C "$dir" rev-parse HEAD)" = "$sha" ] || { log "PIN MISMATCH for $url"; return 1; }
}
fetch_file() { # URL SHA256 DEST
  [ -f "$3" ] && echo "$2  $3" | sha256sum -c --quiet - 2>/dev/null && return 0
  curl -fsSL --proto '=https' --max-time 600 -o "$3.part" "$1" && mv "$3.part" "$3"
  echo "$2  $3" | sha256sum -c --quiet - || { log "SHA256 MISMATCH $3"; rm -f "$3"; return 1; }
}
try() { local what=$1; shift; mkdir -p "$W/$ITEM"; if "$@"; then log "ok:   $what"; else log "FAIL: $what"; echo "$what" >> "$W/${ITEM}/BUILD_LOG"; fi; }
unzip_py() { python3 -I -c 'import sys,zipfile; zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])' "$1" "$2"; }

do_check() { ITEM=check; mkdir -p "$W/check"
  uptime; df -h "$HOME" | tail -1
  for v in 0.0.19 0.0.21 0.0.22; do [ -x "$(bl $v)" ] && "$(bl $v)" --version || echo "missing blood $v"; done
  "$RUSTC" -V; "$CARGO" -V; clang --version | head -1; gcc --version | head -1; python3 --version
  for t in taskset gzip make git curl ld.lld dpkg-deb nproc; do command -v $t >/dev/null && echo "have $t" || echo "MISSING $t"; done
  "$RUSTUP" target list --installed 2>/dev/null || true; }

do_pixels() { ITEM=pixels; local d=$W/pixels; mkdir -p "$d/bin"
  fetch_git pixels https://github.com/bebuu-998/rattle-vs-blood-vs-rust a2a01b10c0508ac5cce55f043863e881ac72160a "$d/src" || return 1
  try fixtures python3 -I "$T/pixels_fixtures.py" "$d/data"
  # Original used numpy + imageio-ffmpeg (downloads an ffmpeg binary) on a cat portrait; not done here.
  try rust-gnu "$RUSTC" -C opt-level=3 "$d/src/src/restore.rt" -o "$d/bin/rust-gnu"
  if "$RUSTUP" target add x86_64-unknown-linux-musl >/dev/null 2>&1; then   # official rust-lang.org download, ~40 MB
    try rust-musl "$RUSTC" --target x86_64-unknown-linux-musl -C linker=rust-lld -C opt-level=3 "$d/src/src/restore.rt" -o "$d/bin/rust-musl"
  else log "musl target not installable: rust-musl skipped"; fi
  for v in $VERS; do
    local b=$d/build-$v; rm -rf "$b"; mkdir -p "$b/pixels"; cp "$d"/src/src/main.blood "$d"/src/src/package.blood "$b/pixels/"
    try "blood-$v" bash -c "cd '$b/pixels' && '$(bl $v)' build --release --opt 3 -o '$d/bin/blood-$v'"
  done
  log "Rattle build is NOT fetched (third-party prebuilt compiler, needs bubblewrap): that column is skipped."; }

do_langbench() { ITEM=langbench; local d=$W/lang-speed-bench; mkdir -p "$d/build"
  fetch_git langbench https://github.com/Shomvel/lang-speed-bench 10a4969c0df9e0e6fe5dc7eb96843e7b4e98628b "$d/src" || return 1
  local SL=${LB_SLUGS:-"raster2d mini-wasm mini-sql mini-uv cdcl-sat zlib"}
  local R=$RUSTC
  if [ "${LB_RUST_PIN:-0}" = 1 ]; then   # optional, ~0.6 GB: the pinned Rust 1.94.1 of the original
    "$RUSTUP" toolchain install 1.94.1 --profile minimal >/dev/null 2>&1 && R=$HOME/.rustup/toolchains/1.94.1-x86_64-unknown-linux-gnu/bin/rustc; fi
  # Network, pinned by SHA-256: Silesia + nativejson (raw.githubusercontent.com), SAT files (benchmark-database.de),
  # TPC-H dbgen tarball (codeload.github.com; compiled with gcc and RUN locally), Ghostscript Tiger SVG (wikimedia).
  try data python3 -I "$T/langbench_build.py" data "$d/src" "$d/data" $SL
  try build-cpp env LB_JOBS=$JOBS RUSTC="$R" CLANGXX=clang++ python3 -I "$T/langbench_build.py" build "$d/src" "$d/build" cpp cpp $SL
  try build-rust env LB_JOBS=$JOBS RUSTC="$R" python3 -I "$T/langbench_build.py" build "$d/src" "$d/build" rust rust $SL
  for v in 0.0.19 0.0.21 0.0.22; do [ -x "$(bl $v)" ] || continue
    try "build-blood-$v" env LB_JOBS=$JOBS BLOOD_BIN="$(bl $v)" python3 -I "$T/langbench_build.py" build "$d/src" "$d/build" "blood-$v" blood $SL
  done; }

do_wasm_clang() { ITEM=wasm-clang; local d=$W/tools/clang19; mkdir -p "$d" "$W/tools/debs"   # ~55 MB download, ~0.5 GB unpacked
  # Ubuntu 24.04 packages (clang 19.1.1); unpacked with dpkg-deb into the home folder, no root.
  while read -r name file sha; do
    fetch_file "https://archive.ubuntu.com/ubuntu/$file" "$sha" "$W/tools/debs/$(basename "$file")" && dpkg-deb -x "$W/tools/debs/$(basename "$file")" "$d"
  done <<'L'
clang-19 pool/universe/l/llvm-toolchain-19/clang-19_19.1.1-1ubuntu1~24.04.2_amd64.deb 1b5db5ca78b9a4fa965c8f43b13770224f5cc8f05f691bbde95622c5de667ffb
lld-19 pool/universe/l/llvm-toolchain-19/lld-19_19.1.1-1ubuntu1~24.04.2_amd64.deb fd93a9cee54978711b9334f4a6b5cded857e5360e93e350c854d3ddff5282b23
libclang-cpp19 pool/universe/l/llvm-toolchain-19/libclang-cpp19_19.1.1-1ubuntu1~24.04.2_amd64.deb c0e5aba5eea37be41d0b46ddd96a2f582eae96b1f445bcf09eae44429f3effea
libllvm19 pool/main/l/llvm-toolchain-19/libllvm19_19.1.1-1ubuntu1~24.04.2_amd64.deb a62f1074eb7aecf10e00fed9c7c967dc6c801fae444a40b8007e246320f5ee15
libclang-common-19-dev pool/universe/l/llvm-toolchain-19/libclang-common-19-dev_19.1.1-1ubuntu1~24.04.2_amd64.deb 951e803e3540e2d1513f44fad07d179a85dc82b8cbb060f09ae3c602e47a8695
llvm-19-linker-tools pool/universe/l/llvm-toolchain-19/llvm-19-linker-tools_19.1.1-1ubuntu1~24.04.2_amd64.deb 206e9d78735080e2604011f78ad7ae63fe74f18b34cd3c85ea1be0e2b0c86af1
libclang1-19 pool/universe/l/llvm-toolchain-19/libclang1-19_19.1.1-1ubuntu1~24.04.2_amd64.deb ca0340e157ab40939d40b88eb17bb14532854df631bd6fa7c6fe538401d2080e
L
  mkdir -p "$W/tools/clang19-bin"
  for t in clang wasm-ld; do printf '#!/bin/sh\nexport LD_LIBRARY_PATH=%s/usr/lib/x86_64-linux-gnu${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}\nexec %s/usr/lib/llvm-19/bin/%s "$@"\n' "$d" "$d" "$t" > "$W/tools/clang19-bin/$t"; chmod +x "$W/tools/clang19-bin/$t"; done
  "$W/tools/clang19-bin/clang" --version | head -1; "$W/tools/clang19-bin/wasm-ld" --version | head -1; }

do_node() { ITEM=node; local d=$W/tools; mkdir -p "$d"   # 35 MB, only for the optional wasm speed duel
  fetch_file https://nodejs.org/dist/v26.14.0/node-v26.14.0-linux-x64.tar.xz 9d71dc178e15eb59247e7acfc863b1ad501d0c8feffbec81ff775d43cfb0e8f1 "$d/node.tar.xz" || return 1
  python3 -I -c 'import sys,tarfile; tarfile.open(sys.argv[1]).extractall(sys.argv[2], filter="data")' "$d/node.tar.xz" "$d"
  "$d/node-v26.14.0-linux-x64/bin/node" --version; }

do_wasm() { ITEM=wasm; local d=$W/wasm; mkdir -p "$d/out"
  [ -x "$W/tools/clang19-bin/clang" ] || do_wasm_clang; ITEM=wasm
  "$RUSTUP" target add wasm32-unknown-unknown >/dev/null 2>&1 || log "wasm32 target not installable"
  local tag sha
  for v in $VERS; do
    case $v in 0.0.19) sha=2d107f137191b2c89b36998034017627a48fbf34;; 0.0.22) sha=0d07ddcf89721ce27cff19f8a346029fc0f28937;; *) continue;; esac
    local s=$d/blood-src-$v; fetch_git blood https://github.com/anomalyco/blood "$sha" "$s" || continue   # ~130 MB each
    python3 -I - "$s/workspace.blood" <<'P'
import sys; p=sys.argv[1]; t=open(p).read()
if '"bench/wasm/blood"' not in t:
    t=t.replace('"bench/wasm/resolver-probe"','"bench/wasm/resolver-probe", "bench/wasm/blood"',1); open(p,"w").write(t)
print("workspace member present:", '"bench/wasm/blood"' in t)
P
    for prof in speed size; do local f=(); [ $prof = size ] && f=(--opt z)
      try "blood-$v-$prof" bash -c "cd '$s' && BLOOD_CC='$W/tools/clang19-bin/clang' PATH='$W/tools/clang19-bin':\$PATH '$(bl $v)' build bench.wasm.root -o '$d/out/blood-$v-$prof.wasm' --cdylib --target wasm32-unknown-unknown ${f[*]:-}"
    done
  done
  local rs=$d/blood-src-0.0.22/bench/wasm/rust    # the Rust half is identical in both tags (checked at pin time: not confirmed for 0.0.19)
  if [ -d "$rs" ]; then
    try rust-speed bash -c "cd '$rs' && CARGO_TARGET_DIR='$d/rt-speed' '$CARGO' build --release --locked --target wasm32-unknown-unknown -j $JOBS && cp '$d/rt-speed/wasm32-unknown-unknown/release/bench_wasm_rust.wasm' '$d/out/rust-speed.wasm'"
    try rust-size bash -c "cd '$rs' && CARGO_PROFILE_RELEASE_OPT_LEVEL=z CARGO_TARGET_DIR='$d/rt-size' '$CARGO' build --release --locked --target wasm32-unknown-unknown -j $JOBS && cp '$d/rt-size/wasm32-unknown-unknown/release/bench_wasm_rust.wasm' '$d/out/rust-size.wasm'"
  fi
  ls -l "$d/out"; }

do_bhexyl() { ITEM=bhexyl; local d=$W/bhexyl; mkdir -p "$d/bin" "$d/input"
  fetch_git bhexyl https://github.com/sharifhsn/bhexyl 9d6011d68b754f0257271679578c9b3026f276df "$d/src" || return 1
  for v in $VERS; do
    try "blood-$v-fast" bash -c "cd '$d/src' && '$(bl $v)' build bhexyl.main --opt 3 --lto thin -o '$d/bin/bhexyl-fast-$v'"
    try "blood-$v-z"    bash -c "cd '$d/src' && '$(bl $v)' build bhexyl.main --opt z --lto full -o '$d/bin/bhexyl-z-$v'"
  done
  # crates.io downloads, versions fixed by Cargo.lock (--locked); the rust-nostd crate has no dependencies.
  try rust-idiomatic bash -c "cd '$d/src/rust-idiomatic' && CARGO_TARGET_DIR='$d/target-idiomatic' '$CARGO' build --release --locked -j $JOBS && cp '$d/target-idiomatic/release/hexyl' '$d/bin/hexyl-idiomatic'"
  try rust-nostd bash -c "cd '$d/src/rust-nostd' && CARGO_TARGET_DIR='$d/target-nostd' '$CARGO' build --release --locked -j $JOBS && cp '$d/target-nostd/release/hexyl' '$d/bin/hexyl-nostd'"
  # Inputs are NOT given in the README; these are seeded stand-ins of the stated sizes.
  python3 -I - "$d/input" <<'P'
import os,random,sys
o=sys.argv[1]; M=1<<20
def w(n,b):
    p=os.path.join(o,n)
    if not os.path.exists(p): open(p,"wb").write(b)
r=random.Random(1)
w("ascii64.txt",(b"The quick brown fox jumps over the lazy dog 0123456789\n"*((64*M)//55+1))[:64*M])
w("bin64.bin",r.randbytes(64*M)); w("zeros256.bin",bytes(256*M)); w("bin16.bin",r.randbytes(16*M))
w("hello.txt",b"hello world\n"); w("empty.bin",b""); w("bin1m.bin",r.randbytes(M))
P
  ls -l "$d/bin"; }

do_btree() { ITEM=btree; local d=$W/btree; mkdir -p "$d/bin"
  fetch_file https://news.sulat.com/wp-content/uploads/2026/12/blood-benchmarks.zip 44819e3e8a363e7ca9f43fd1b062ab7893a954bda57bc85b85a1e16a288f168e "$d/blood-benchmarks.zip" || return 1
  [ -d "$d/zip" ] || unzip_py "$d/blood-benchmarks.zip" "$d/zip"
  local z=$d/zip/blood-benchmarks
  fetch_git bbtree https://github.com/XiangpengHao/bbtree 6b74e0420bf92c418a46a8c4127f9c59ae94a90c "$d/bbtree" || return 1
  # "Rust original": the zip's messy-keys/rust driver over the real bbtree crate (the article's own
  # bench/reference.rs is NOT in the zip). Two copies: web-address keys as shipped, and the benchmark's
  # tenant/region/service keys (one function swapped).
  for k in url tenant; do
    rm -rf "$d/ref-$k"; cp -r "$z/messy-keys/rust" "$d/ref-$k"; ln -sfn "$d/bbtree" "$d/ref-$k/bbtree-src"
    if [ $k = tenant ]; then python3 -I - "$d/ref-tenant/src/main.rs" <<'P'
import re,sys; p=sys.argv[1]; s=open(p).read()
s,n=re.subn(r'(&o,\s*)messy(,)',r'\1tenant\2',s,count=1); assert n==1
s+='\nfn tenant(x: u64) -> String { format!("tenant/region/service/{x:016x}") }\n'; open(p,"w").write(s)
P
    fi
    try "ref-rust-$k" bash -c "cd '$d/ref-$k' && RUSTFLAGS='-C target-cpu=x86-64-v3' CARGO_TARGET_DIR='$d/target-ref-$k' '$CARGO' build --release --locked -j $JOBS && cp '$d/target-ref-$k/release/bbtree-messy' '$d/bin/rust-ref-$k'"
  done
  for t in astra:rust-twin opus:bbtree; do m=${t%%:*}; b=${t##*:}
    try "rust-twin-$m" bash -c "cd '$z/rust-twins/$m' && CARGO_TARGET_DIR='$d/target-twin-$m' '$CARGO' build --release --frozen -j $JOBS && cp '$d/target-twin-$m/release/$b' '$d/bin/rust-twin-$m'"
  done
  for v in $VERS; do for m in astra opus neon m4 kimi deepseek; do
    rm -rf "$d/p-$v-$m"; cp -r "$z/ports/$m" "$d/p-$v-$m"; rm -rf "$d/p-$v-$m/.blood"
    try "blood-$v-$m" bash -c "cd '$d/p-$v-$m' && '$(bl $v)' build --release -o '$d/bin/blood-$v-$m'"
    if [ "${BTREE_MESSY:-0}" = 1 ]; then   # the article's web-address-key variants of the ports
      rm -rf "$d/m-$v-$m"; cp -r "$z/messy-keys/$m" "$d/m-$v-$m"
      try "blood-$v-$m-url" bash -c "cd '$d/m-$v-$m' && '$(bl $v)' build --release -o '$d/bin/blood-$v-$m-url'"
    fi
  done; done
  ls -l "$d/bin"; }

do_bloodlab() { ITEM=bloodlab; local d=$W/bloodlab; mkdir -p "$d/bin"
  fetch_git blood-lab https://github.com/lucaswilliameufrasio/blood-lab fdbb743cbde0d7b1fd5371298306d5a218ab49d4 "$d/src" || return 1
  try rust-default bash -c "cd '$d/src/bench/rust' && RUSTFLAGS='-C target-cpu=x86-64-v3' CARGO_TARGET_DIR='$d/target-rs' '$CARGO' build --release --locked && cp '$d/target-rs/release/simrs' '$d/bin/simrs-default'"
  try rust-overflow bash -c "cd '$d/src/bench/rust' && RUSTFLAGS='-C target-cpu=x86-64-v3 -C overflow-checks=yes' CARGO_TARGET_DIR='$d/target-rs-oc' '$CARGO' build --release --locked && cp '$d/target-rs-oc/release/simrs' '$d/bin/simrs-overflow'"
  for v in 0.0.19 0.0.21 0.0.22; do [ -x "$(bl $v)" ] || continue
    rm -rf "$d/b-$v"; mkdir -p "$d/b-$v"; cp -r "$d/src/bench/blood/." "$d/b-$v/"
    try "blood-$v" bash -c "cd '$d/b-$v' && BLOOD_CPU=x86-64-v3 '$(bl $v)' build --release -o '$d/bin/simbench-$v'"
  done
  # WASM size: own two-member workspace (sim + web), avoids the HTTP/SQLite server and `blood pkg fetch`.
  [ -x "$W/tools/clang19-bin/clang" ] || { do_wasm_clang; ITEM=bloodlab; }
  for v in 0.0.19 0.0.21 0.0.22; do [ -x "$(bl $v)" ] || continue
    rm -rf "$d/w-$v"; mkdir -p "$d/w-$v"; cp -r "$d/src/sim" "$d/src/web" "$d/w-$v/"; printf 'Workspace {\n    members: ["sim", "web"]\n}\n' > "$d/w-$v/workspace.blood"
    try "wasm-$v" bash -c "cd '$d/w-$v' && BLOOD_CC='$W/tools/clang19-bin/clang' PATH='$W/tools/clang19-bin':\$PATH '$(bl $v)' build web.root --target wasm32-unknown-unknown --emit cdylib -o '$d/bin/game-$v.wasm'"
  done
  "$RUSTUP" target add wasm32-unknown-unknown >/dev/null 2>&1
  try wasm-rust bash -c "cd '$d/src/bench/rust' && CARGO_TARGET_DIR='$d/target-rs-wasm' '$CARGO' build --release --locked --target wasm32-unknown-unknown && cp '$d/target-rs-wasm/wasm32-unknown-unknown/release/simrs.wasm' '$d/bin/simrs.wasm'"
  ls -l "$d/bin"; }

do_receipts() { ITEM=receipts; local d=$W/receipts; mkdir -p "$d/proj"
  fetch_git receipts https://github.com/Folch/blood-receipts 42423bd0c81034876236eea00a79584af8bcfc2d "$d/src" || return 1
  for n in 500 2000; do [ -d "$d/proj/p$n" ] || python3 -I "$d/src/scripts/gen-project.py" $n "$d/proj/p$n"; done; }

[ $# -ge 1 ] || { sed -n 2,5p "$0"; exit 2; }
for it in "$@"; do case $it in
  check) do_check;; pixels) do_pixels;; langbench) do_langbench;; wasm) do_wasm;; wasm-clang) do_wasm_clang;; node) do_node;;
  bhexyl) do_bhexyl;; btree) do_btree;; bloodlab) do_bloodlab;; receipts) do_receipts;;
  all) do_check; do_receipts; do_bloodlab; do_pixels; do_langbench; do_bhexyl; do_btree; do_wasm;;
  *) echo "unknown item $it"; exit 2;; esac; done
