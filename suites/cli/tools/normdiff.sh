#!/bin/bash
# normdiff.sh CMD [ARGS...]: run a unified-diff command, drop everything before the first hunk and any text after the
# closing @@ of each hunk header (git's xfuncname suffix), as the film-cli6 receipt's external parity check does.
# Exit code is the diff's own.
set -o pipefail
"$@" | sed -n -e '/^@@ /,$p' | sed -e 's/^\(@@ [^@]* @@\).*/\1/'
