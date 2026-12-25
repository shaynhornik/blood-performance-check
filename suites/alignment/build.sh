#!/bin/sh
# Builds the three programs. Run on the desktop.
set -e
export PATH=$HOME/.cargo/bin:$PATH
cd "$(dirname "$0")" && mkdir -p bin
clang -O3 -march=native -std=c11 -o bin/dot_c c/dotbench.c
(cd rust && RUSTFLAGS="-C target-cpu=native" cargo build --release -q && cp target/release/dotbench ../bin/dot_rust)
for v in 0.0.19 0.0.22; do
    (cd blood && $HOME/.blood/toolchains/v$v/blood build dotbench.main --release --opt 3 --lto thin -o ../bin/dot_blood_$v >/dev/null)
done
ls -l bin
