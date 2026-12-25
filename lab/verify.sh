#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
sha256sum --quiet -c SHA256SUMS
node tests.mjs
node cross.mjs
node wire-test.mjs
node example.mjs
python3 audit.py | diff -u results.csv -
python3 build.py
sha256sum --quiet -c SHA256SUMS
if [[ "${1:-}" = "--browser" ]]; then python3 browser.py; fi
