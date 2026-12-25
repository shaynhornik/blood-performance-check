#!/bin/bash
# sorted.sh CMD [ARGS...]: run CMD, sort its output as LC_ALL=C sort does (the vendor's --verify-sort),
# and exit with CMD's own exit code. Adds a sort process to the timing: use only to compare output, not as the timed command
# unless the row says so.
set -o pipefail
"$@" | LC_ALL=C sort
