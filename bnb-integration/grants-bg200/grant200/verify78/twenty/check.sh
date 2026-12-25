#!/bin/sh
# Replay with fixed local tools. The unmeasured Rust lane remains explicit.
set -eu
cd "$(dirname "$0")"
: "${LEAN:?set LEAN to the pinned executable}"
export LEAN
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python3 -B pins.py
python3 -B audit.py > "$tmp/audit.csv"
cmp "$tmp/audit.csv" audit.csv
mkdir "$tmp/cases"
python3 -B fixtures.py "$tmp/cases" > "$tmp/manifest"
cmp "$tmp/manifest" manifest.json
(cd formal && python3 -B limbs.py) > "$tmp/limbs"
cmp "$tmp/limbs" formal/limbs.txt
for variant in native accelerated; do
 export BUDGET_BUILD="$tmp/$variant"
 if [ "$variant" = native ]; then
  sh build.sh
  receipt=api-checks.json
 else
  sh accelerated/build-memory.sh
  node accelerated/test.mjs "$BUDGET_BUILD/review" > "$tmp/additional"
  cmp "$tmp/additional" accelerated/tests.json
  receipt=accelerated/api-checks.json
 fi
 node demo.mjs > "$tmp/demo"
 cmp demo.json "$tmp/demo"
 node native/test.mjs "$BUDGET_BUILD/review" > "$tmp/results"
 cmp "$tmp/results" native/tests.json
 node test.mjs "$tmp/cases" > "$tmp/api"
 cmp "$tmp/api" "$receipt"
 REVIEW="$BUDGET_BUILD/review" sh formal/check.sh > "$tmp/proofs"
 tail -1 "$tmp/proofs"
done
sh accelerated/formal/check.sh > "$tmp/bitmap"
python3 -B rust/compare.py --cpp-smoke > "$tmp/rust-smoke"
cmp "$tmp/rust-smoke" rust/smoke.json
if python3 -B rust/compare.py > "$tmp/rust-paired";then
 cat "$tmp/rust-paired"
else
 status=$?
 [ "$status" = 2 ] || exit "$status"
 grep -q '"rust_measured": false' "$tmp/rust-paired" || exit 1
 cat "$tmp/rust-paired"
fi
echo 'Rechecked timing tables, 10 full response fingerprints, both native paths and 30 Lean dependency traces.'
