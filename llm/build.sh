#!/bin/sh
# Builds every engine on the desktop: the timed builds, and "phases" builds that also report
# where the time went. Run from the project folder on the machine that has the compilers.
set -e
export PATH=$HOME/.cargo/bin:$PATH
cd "$(dirname "$0")" && mkdir -p bin
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT      # copies with the phase timers switched on
clang -O3 -march=native -std=c11 -o bin/run_c c/run.c -lm
clang -O3 -march=native -std=c11 -DPHASES -o bin/phases_c c/run.c -lm
(cd rust && RUSTFLAGS="-C target-cpu=native" cargo build --release -q && cp target/release/run_rust ../bin/run_rust)
cp -r rust "$T/phases_rust" && rm -rf "$T/phases_rust/target" && sed -i 's/const PHASES: bool = false;/const PHASES: bool = true;/' "$T"/phases_rust/src/main.rs
(cd "$T/phases_rust" && RUSTFLAGS="-C target-cpu=native" cargo build --release -q) && cp "$T"/phases_rust/target/release/run_rust bin/phases_rust
cp -r blood "$T/phases_blood" && sed -i 's/priv const PHASES: bool = false/priv const PHASES: bool = true/' "$T"/phases_blood/main.blood
for v in 0.0.19 0.0.22; do
    B=$HOME/.blood/toolchains/v$v/blood
    (cd blood && $B build llm.main --release --opt 3 --lto thin -o ../bin/run_blood_$v >/dev/null)
    (cd "$T/phases_blood" && $B build llm.main --release --opt 3 --lto thin -o "$OLDPWD/bin/phases_blood_$v" >/dev/null)
done
ls bin
