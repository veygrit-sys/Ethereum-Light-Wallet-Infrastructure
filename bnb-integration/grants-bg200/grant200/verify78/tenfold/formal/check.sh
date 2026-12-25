#!/bin/sh
set -eu
cd "$(dirname "$0")"
: "${LEAN:?set LEAN to absolute path of pinned lean executable}"
export LEAN
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python3 precheck.py > "$tmp/precheck.txt"
diff -u precheck.txt "$tmp/precheck.txt"
"$LEAN" -j2 History.lean > "$tmp/axioms.txt"
diff -u axioms.txt "$tmp/axioms.txt"
node cross.mjs > "$tmp/cross.txt"
diff -u cross.txt "$tmp/cross.txt"
cat "$tmp"/*.txt
