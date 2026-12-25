#!/bin/bash
# After night2: the command-line tools (ripgrep headline) and the fair encoder test. usage: night3.sh
cd "$(dirname "$0")" && mkdir -p results
echo "=== cli set-up $(date '+%F %T')"; (cd cli && bash setup.sh 2>&1 | tail -25)
echo "=== fair_image set-up"; (cd fair_image && bash setup.sh > /dev/null && cp bin/sizes.txt ../results/fairimage-sizes.txt && wc -l bin/sizes.txt)
sleep 30
echo "=== cli, threads allowed $(date '+%F %T') $(uptime | sed 's/.*load/load/')"
python3 timecases.py cli/cases.json cli/work results/cli-mt.json 30 all --only _mt
echo "=== cli, one core $(date '+%F %T')"
python3 timecases.py cli/cases.json cli/work results/cli.json 30 4 --skip _mt
echo "=== fair image $(date '+%F %T')"
python3 timecases.py fair_image/cases.json fair_image/work results/fairimage.json 30 4
echo "=== pixels, second look $(date '+%F %T')"
python3 pixels_look/look.py thirdparty/work/pixels/data/input-42.bin 40 4 results/pixels-look.json
echo "=== bhexyl, memory kept $(date '+%F %T')"
python3 timecases.py thirdparty/cases_keepmem.json thirdparty/work results/bhexyl-keepmem.json 30 all
(cd "$(dirname "$0")/../llm" && ./harness/threads.sh 30 lanes > results/threads/lanes.log 2>&1)
echo "NIGHT3-DONE $(date '+%F %T')"
