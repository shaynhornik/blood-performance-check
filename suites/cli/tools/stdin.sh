#!/bin/sh
# stdin.sh FILE CMD [ARGS...]: run CMD with FILE as standard input (exec, so no extra process stays)
f=$1; shift
exec "$@" < "$f"
