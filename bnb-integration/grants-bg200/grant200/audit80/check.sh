#!/bin/sh
set -eu
: "${LEAN:=lean}"
export LEAN
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
node ../test.mjs
node ../round1/check.mjs > "$tmp/cases"
python3 audit.py "$tmp/cases" > "$tmp/audit"
cmp "$tmp/audit" audit.tsv
"$LEAN" -j2 Verified.lean > "$tmp/axioms"
cmp "$tmp/axioms" axioms.txt
node cross.mjs
python3 -B race.py
python3 -B proof.py
node extra.mjs
for mode in tee proof distinct repeat;do python3 -B metrics.py "$mode";done
(cd ../round1 && node integration.mjs)
node bridge.mjs
node ../round1/sdk-compare.mjs
