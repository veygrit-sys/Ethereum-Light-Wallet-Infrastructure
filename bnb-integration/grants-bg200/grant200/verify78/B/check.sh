#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 -B test.py
python3 -B formal.py > formal.txt
"$LEAN" -j2 Bound.lean >> formal.txt
python3 -B costs.py
sh snark/check.sh
python3 -B combine.py
