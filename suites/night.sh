#!/bin/bash
# The unattended timed runs, one after another on one core. Raw results go to results/.
# usage: night.sh STAGE...   (inference clbg lz4 zlib json image regex)
cd "$(dirname "$0")" && mkdir -p results
T="python3 timecases.py vendor/cases.json vendor/work"
for s in "$@"; do
    echo "=== $s  $(date '+%F %T')  $(uptime | sed 's/.*load/load/')"
    case $s in
    inference)
        cd "$(dirname "$0")/../llm"
        for spec in "stories15M 256 30" "stories42M 128 20"; do
            set -- $spec
            python3 harness/bench.py models/$1.bin $2 $3 --cpu 4 --out results/placed/$1.s$2.mix.json "C-0=bin/run_c@0%0" "Rust-0=bin/run_rust@0%0" "B19-0=bin/run_blood_0.0.19@0%0" "B22-0=bin/run_blood_0.0.22@0%0" "B22-both-0=bin/blood_axpy_offsets_0.0.22@0%0" "C-16=bin/run_c@0%16" "Rust-16=bin/run_rust@0%16" "B19-16=bin/run_blood_0.0.19@0%16" "B22-16=bin/run_blood_0.0.22@0%16"
        done
        cd - >/dev/null ;;
    clbg)  $T results/clbg.json 30 4 --only "clbg-kernels" ;;
    lz4|zlib|json|image|regex) $T results/$s.json 30 4 --only "$s |" ;;
    esac
done
echo "NIGHT-DONE $(date '+%F %T')"
