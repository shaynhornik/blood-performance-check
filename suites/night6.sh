#!/bin/bash
# Last loose ends: why two pixel runs disagree, the two image rows, all bhexyl rows on four cores.
cd "$(dirname "$0")"
say() { echo "=== $*  $(date '+%F %T')  $(uptime | sed 's/.*load/load/')"; }
say "pixels, cross test"; python3 pixels_look/cross.py thirdparty/work/pixels/data/input-42.bin thirdparty/work/pixels/bin 40 4 results/pixels-cross.json
say "fair image set-up"; (cd fair_image && bash setup.sh > /dev/null); sleep 5
say "fair image, the disturbed rows"; python3 timecases.py fair_image/cases.json fair_image/work results/fairimage.json 30 4
say "bhexyl, all rows, four cores"; python3 timecases.py thirdparty/cases.json thirdparty/work results/bhexyl-4cores-all.json 30 0,2,4,6 --only "bhexyl | hexyl"
echo "NIGHT6-DONE $(date '+%F %T')"
