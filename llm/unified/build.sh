#!/bin/sh
# Builds the threaded f32 and Q8_0 engines into ../bin/unified. Run on the machine that measures.
#   c_omp_*      clang, OpenMP             c_pool_*    clang, pthread pool and our spin barrier
#   c_nopause_*  c_pool without the pause instruction, which Blood cannot issue
#   c_lanes_*    c_pool with the usual order of additions in the Q8 dot (tokens may differ)
#   rust_*, blood_VERSION
# *_v3 is x86-64-v3, *_native this CPU. Blood takes no such flag here, so v3 is the like-for-like build.
# OpenMP for clang comes from Ubuntu's own packages, unpacked under ../bin, nothing installed.
# CLANG, CARGO and BLOOD_DIR (holding v0.0.19 and v0.0.22) can be set from outside.
set -e
cd "$(dirname "$0")"
CLANG=${CLANG:-clang}
CARGO=${CARGO:-$HOME/.cargo/bin/cargo}
BLOOD_DIR=${BLOOD_DIR:-$HOME/.blood/toolchains}
PATH=$(dirname "$CARGO"):$PATH; export PATH
mkdir -p ../bin/unified
OUT=$(cd ../bin/unified && pwd)

OMP=$OUT/libomp/usr/lib/llvm-18/lib
if [ ! -f "$OMP/libomp.so.5" ] || [ ! -f "$OMP/clang/18/include/omp.h" ]; then
    rm -rf "$OUT/libomp" && mkdir -p "$OUT/libomp/deb"
    (cd "$OUT/libomp/deb" && apt-get download libomp-18-dev libomp5-18)
    for d in "$OUT"/libomp/deb/*.deb; do dpkg-deb -x "$d" "$OUT/libomp"; done
fi

for arch in v3 native; do
    [ $arch = v3 ] && cpu=x86-64-v3 || cpu=native
    C="$CLANG -O3 -march=$cpu -std=c11 -Wall -Wextra c/run.c"
    $C -o "$OUT/c_omp_$arch" -fopenmp -I"$OMP/clang/18/include" -L"$OMP" -Wl,-rpath,"$OMP" -lm
    $C -o "$OUT/c_pool_$arch" -DPOOL -pthread -lm
    $C -o "$OUT/c_nopause_$arch" -DPOOL -DNO_PAUSE -pthread -lm
    $C -o "$OUT/c_lanes_$arch" -DPOOL -DQ8_LANES -pthread -lm
    (cd rust && CARGO_TARGET_DIR="$OUT/target_$arch" RUSTFLAGS="-C target-cpu=$cpu" "$CARGO" build --release --locked -q)
    cp "$OUT/target_$arch/release/run_rust" "$OUT/rust_$arch"
done
for v in 0.0.19 0.0.22; do
    (cd blood && "$BLOOD_DIR/v$v/blood" build llm.main --release --opt 3 --lto thin -o "$OUT/blood_$v" >/dev/null)
done
ls "$OUT"
