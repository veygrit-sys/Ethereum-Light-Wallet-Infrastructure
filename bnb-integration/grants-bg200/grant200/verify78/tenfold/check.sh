#!/bin/sh
# Ordinary offline replay. No creation of GitHub Actions, network requests or orders.
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python3 -B pins.py
sh ../allfit/check.sh
node qa.mjs >"$tmp/qa"
cmp "$tmp/qa" qa.json
python3 -B report.py > "$tmp/report"
cmp "$tmp/report" results.csv
python3 -B native-bench.py > "$tmp/native"
cmp "$tmp/native" native-results.csv
python3 -B native-bench.py --repeat > "$tmp/repeat"
cmp "$tmp/repeat" native-repeat-results.csv
export TENFOLD_BUILD="$tmp/build"
sh native/build.sh
node native/test.mjs > "$tmp/test"
cmp "$tmp/test" native/test.json
sh packed-native/build.sh
node reuse/tests.mjs > "$tmp/slab"
cmp "$tmp/slab" reuse/qa.json
sh packed-native/test.sh > "$tmp/cpp"
cmp "$tmp/cpp" packed-native/qa.json
python3 -B reuse/trial.py > "$tmp/js-results"
cmp "$tmp/js-results" reuse/results.csv
python3 -B packed-native/run.py > "$tmp/cpp-results"
cmp "$tmp/cpp-results" packed-native/results.csv
python3 -B packed-native/run.py --repeat > "$tmp/cpp-repeat"
cmp "$tmp/cpp-repeat" packed-native/repeat-results.csv
sh formal/check.sh
(cd formal && node bridge.mjs) > "$tmp/bridge"
cmp "$tmp/bridge" formal/bridge.txt
cat "$tmp/qa" "$tmp/test" "$tmp/bridge"
echo 'Replayed JS, native JSON, Lean, SAT, SMT and cross-runtime checks. Verified archived main timing tables.'
