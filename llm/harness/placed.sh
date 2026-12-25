#!/bin/sh
# Every block of every engine placed by the same allocator (see suites/place).
# usage: placed.sh MODEL STEPS ROUNDS CPU "OFF[:STAGGER] ..."
cd "$(dirname "$0")/.." && mkdir -p results/placed
P=$(pwd)/../suites/place/bin/place.so
M=$1; S=$2; R=$3; CPU=$4
uptime
for c in $5; do
    off=${c%%:*}; st=0; case $c in *:*) st=${c##*:};; esac
    python3 harness/bench.py models/$M.bin $S $R --cpu $CPU --env LD_PRELOAD=$P --env PLACE_OFF=$off --env PLACE_STAGGER=$st \
        --out results/placed/$M.s$S.off$off.st$st.json C=bin/run_c@0 Rust=bin/run_rust@0 Blood-0.0.19=bin/run_blood_0.0.19@0 Blood-0.0.22=bin/run_blood_0.0.22@0
done
uptime
