#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
: "${LEAN:?Set LEAN to the local 4.30 executable}"
export LEAN
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export BUDGET_BUILD="$tmp/bin"
sh pipeline/build.sh
sh pipeline/target/build.sh
sh pipeline/pool/build.sh
sh pipeline/formal/check.sh
sh pipeline/id/check.sh
python3 -B pipeline/rust/audit.py
mkdir "$tmp/in"
python3 -B fixtures.py "$tmp/in" > "$tmp/manifest"
cmp "$tmp/manifest" manifest.json
python3 -B pipeline/unicode.py "$tmp/in" > "$tmp/ex"
cmp "$tmp/ex" pipeline/extra.json
for f in digits sink;do
 g++ -std=c++17 -O3 -Wall -Wextra -Werror -pthread pipeline/$f.cpp -o "$tmp/$f"
done
"$tmp/digits"
"$tmp/sink" "$tmp/in/combined-varied"
sed -e 's@#include "output.h"@#include "target/buffer.h"@' -e 's/batch::file(/bounded::file(/g' pipeline/sink.cpp |
 g++ -std=c++17 -O3 -Wall -Wextra -Werror -pthread -Ipipeline -x c++ - -o "$tmp/qtest"
"$tmp/qtest" "$tmp/in/combined-varied"
sed -e 's@#include "output.h"@#include "target/buffer.h"@' -e 's/batch::file(/bounded::file(/g' pipeline/sink.cpp |
 g++ -DBUDGET_TRANSFER -std=c++17 -O3 -Wall -Wextra -Werror -pthread -Ipipeline -x c++ - -o "$tmp/pooltest"
"$tmp/pooltest" "$tmp/in/combined-varied"
node pipeline/test.mjs > "$tmp/integration"
cmp "$tmp/integration" pipeline/integration.json
cat "$tmp/integration"
for kind in review queued pool; do
 mkdir "$tmp/$kind"
 ln -s "$BUDGET_BUILD/$kind" "$tmp/$kind/review"
 ln -s "$BUDGET_BUILD/review.node" "$tmp/$kind/review.node"
 BUDGET_BUILD="$tmp/$kind" node pipeline/test.mjs > "$tmp/$kind/test"
 cmp "$tmp/$kind/test" pipeline/integration.json
 node accelerated/test.mjs "$BUDGET_BUILD/$kind" > "$tmp/ids"
 cmp "$tmp/ids" accelerated/tests.json
 REVIEW="$BUDGET_BUILD/$kind" sh formal/check.sh > "$tmp/cross"
 tail -1 "$tmp/cross"
done
python3 -B pipeline/study.py > "$tmp/table"
cmp "$tmp/table" pipeline/results.csv
python3 -B pipeline/target/study_target.py > "$tmp/extra"
cmp "$tmp/extra" pipeline/target/results.csv
python3 -B pipeline/pool/study_pool.py > "$tmp/pooltable"
cmp "$tmp/pooltable" pipeline/pool/results.csv
python3 -B pipeline/analyze.py > "$tmp/overall"
cmp "$tmp/overall" pipeline/audit.csv
python3 -B pipeline/verify.py "$tmp/in" "$BUDGET_BUILD"
if python3 -B pipeline/rust/run.py > "$tmp/rust"; then
 python3 -B pipeline/rust/audit.py "$tmp/rust"
else
 err=$?
 [ "$err" = 2 ] && grep -q '"rust_measured": false' "$tmp/rust" || exit 1
 cat "$tmp/rust"
fi
