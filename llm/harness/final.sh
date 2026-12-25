#!/bin/sh
# The full single-thread comparison. Run on a quiet machine: sh harness/final.sh [ROUNDS] [CPU]
cd "$(dirname "$0")/.." && mkdir -p results
R=${1:-30}; CPU=${2:-4}
E="bin/run_c bin/run_rust bin/run_blood_0.0.19 bin/run_blood_0.0.22"
for spec in "synthetic_l3 128" "stories15M 128" "stories42M 64"; do
    set -- $spec
    echo "=== $1: as written (C buffers aligned; Rust and Blood vectors wherever the allocator puts them)"
    python3 harness/bench.py models/$1.bin $2 $R --cpu $CPU --out results/$1.default.json C=bin/run_c Rust=bin/run_rust Blood-0.0.19=bin/run_blood_0.0.19 Blood-0.0.22=bin/run_blood_0.0.22
    echo "=== $1: every engine's buffers on a 32-byte boundary"
    python3 harness/bench.py models/$1.bin $2 $R --cpu $CPU --mapped --out results/$1.aligned.json C=bin/run_c@4 Rust=bin/run_rust@4 Blood-0.0.19=bin/run_blood_0.0.19@4 Blood-0.0.22=bin/run_blood_0.0.22@4
    echo "=== $1: every engine's buffers 16 bytes past a boundary (where malloc puts a large block)"
    python3 harness/bench.py models/$1.bin $2 $R --cpu $CPU --mapped --out results/$1.unaligned.json C=bin/run_c@0 Rust=bin/run_rust@0 Blood-0.0.19=bin/run_blood_0.0.19@0 Blood-0.0.22=bin/run_blood_0.0.22@0
done
echo FINAL-DONE
