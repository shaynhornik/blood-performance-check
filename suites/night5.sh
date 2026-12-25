#!/bin/bash
# Everything still open, one after another, on a machine that other work also uses: every harness waits
# for quiet and repeats disturbed rounds (quiet.py). Most important first.
cd "$(dirname "$0")"; L=$(pwd)/../llm
say() { echo "=== $*  $(date '+%F %T')  $(uptime | sed 's/.*load/load/')"; }
say "8-bit kernels, placement, memory"
(cd $L && ./unified/variants.sh > results/threads/variants.log 2>&1; ./harness/threads.sh 30 kernels place8 sharedl3 memkeep lanes > results/threads/kernels.log 2>&1; tail -1 results/threads/kernels.log)
./night4.sh 2>&1
say "pixels, second look"
python3 pixels_look/look.py thirdparty/work/pixels/data/input-42.bin 40 4 results/pixels-look.json
say "fair image, the disturbed rows"
python3 timecases.py fair_image/cases.json fair_image/work results/fairimage.json 30 4
say "bhexyl: memory kept, then the same on one core and on four"
python3 timecases.py thirdparty/cases_keepmem.json thirdparty/work results/bhexyl-keepmem.json 30 all
python3 timecases.py thirdparty/cases_keepmem.json thirdparty/work results/bhexyl-1core.json 30 4
python3 timecases.py thirdparty/cases_keepmem.json thirdparty/work results/bhexyl-4cores.json 30 0,2,4,6
echo "NIGHT5-DONE $(date '+%F %T')"
