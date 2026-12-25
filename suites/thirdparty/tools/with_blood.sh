#!/bin/bash
# with_blood.sh VERSION CMD ARGS... : put the full-path toolchain first on PATH as "blood" and run CMD.
# VERSION is 0.0.19, 0.0.21 or 0.0.22. Does not use the user's default `blood`.
set -euo pipefail
v=$1; shift
d=$(cd "$(dirname "$0")/.." && pwd)/work/bin/blood-$v
[ -x "$d/blood" ] || { echo "run setup.sh check first: $d/blood missing" >&2; exit 2; }
export PATH="$d:$HOME/.cargo/bin:$PATH"
exec "$@"
