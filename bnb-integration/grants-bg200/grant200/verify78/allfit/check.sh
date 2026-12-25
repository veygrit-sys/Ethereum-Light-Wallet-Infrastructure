#!/bin/sh
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python3 -B - <<'PY'
from pathlib import Path
import hashlib
paths={'../performance/optimized.mjs':'23e8da3c7af8a40729b3f2c0b04cf9c76cae9a57','../../round1/core.mjs':'b74fda5bea8e5feae76ed6cd8cb35da81f567c0f','../../modules.mjs':'68e79faed2f35eee28ed1fb310569eb981f3d933'}
for p,h in paths.items():
 b=Path(p).read_bytes()
 if hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()!=h:raise SystemExit(p)
PY
node test.mjs >"$tmp/tests"
cmp tests.json "$tmp/tests"
node check-extra.mjs >"$tmp/extra"
cmp extra.json "$tmp/extra"
python3 -B report.py >"$tmp/results"
cmp results.csv "$tmp/results"
(cd initial && python3 -B ../report.py) >"$tmp/old"
cmp initial/results.csv "$tmp/old"
echo 'PASS: both archived trials and current differential checks'
