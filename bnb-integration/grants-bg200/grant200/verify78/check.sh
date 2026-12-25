#!/bin/sh
set -eu
cd "$(dirname "$0")"
: "${LEAN:?}" "${SNARKJS_BUNDLE:?}" "${BEP702:?}" "${BNB_BUDGET_SOURCE:?}" "${STAGE1_DIR:?}" "${G150_DIR:?}" "${RECEIPT_DIR:?}"
python3 -B pins.py
node ../test.mjs
node demo.mjs > demo.json
sh A/check.sh
sh B/check.sh
sh C/check.sh "$BEP702" > C/run.log
grep 'depends on axioms' C/run.log > C/axioms.txt
rm C/run.log
(cd D && sh check.sh)
(cd performance && sh check.sh)
python3 -B audit.py
(cd application && python3 -B validate.py)
