#!/bin/sh
# tonull.sh CMD ARGS... : run with stdout discarded (throughput to /dev/null), exit code passed on
exec "$@" >/dev/null
