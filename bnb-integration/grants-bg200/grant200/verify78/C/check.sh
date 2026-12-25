#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 -B oracle.py "$@"
if [ -n "${LEAN:-}" ]; then "$LEAN" -j2 Scope.lean; fi
