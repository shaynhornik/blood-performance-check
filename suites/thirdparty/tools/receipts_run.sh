#!/bin/bash
# receipts_run.sh VERSION N REPS : fresh synthetic N-function project in work/receipts/run.XXXX, then the
# author's time-check.py (cold checks of REPS fresh copies, REPS warm incremental edits), then cleanup.
# time-check.py edits the project in place and cannot be re-run on the same folder, hence the fresh one.
set -euo pipefail
v=$1; n=$2; reps=$3
root=$(cd "$(dirname "$0")/.." && pwd)/work/receipts
tmp=$(mktemp -d "$root/run.XXXXXX"); trap 'rm -rf "$tmp"' EXIT
python3 -I "$root/src/scripts/gen-project.py" "$n" "$tmp/p" >/dev/null
"$(dirname "$0")/with_blood.sh" "$v" python3 -I "$root/src/scripts/time-check.py" "$tmp/p" 7 "$reps"
