#!/bin/bash
# The unattended third-party runs, one after another. usage: night2.sh STAGE...
# (bloodlab pixels langbench btree bhexyl compile)   bhexyl uses threads, so it is not pinned.
cd "$(dirname "$0")" && mkdir -p results
T="python3 timecases.py thirdparty/cases.json thirdparty/work"
for s in "$@"; do
    echo "=== $s  $(date '+%F %T')  $(uptime | sed 's/.*load/load/')"
    case $s in
    bloodlab|pixels|langbench) $T results/$s.json 30 4 --only "$s |" ;;
    btree)   $T results/btree.json 15 4 --only "btree |" ;;
    bhexyl)  $T results/bhexyl.json 30 all --only "bhexyl |" ;;
    compile) python3 compilecases.py thirdparty/cases.json thirdparty/work results/compile.json 5 ;;
    esac
done
echo "NIGHT2-DONE $(date '+%F %T')"
