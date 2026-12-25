#!/bin/sh
set -eu
cd "$(dirname "$0")"
: "${LEAN:?set LEAN to an absolute path for the pinned Lean 4.30 compiler}"
export LEAN
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python3 -B precheck.py >"$tmp/precheck.txt"
diff -u precheck.txt "$tmp/precheck.txt"
"$LEAN" -j2 Bitmap.lean >"$tmp/axioms.txt"
diff -u axioms.txt "$tmp/axioms.txt"
python3 -B - <<'PY'
from pathlib import Path
import re
rows=Path('axioms.txt').read_text().splitlines()
if len(rows)!=11:raise RuntimeError('count')
for row in rows:
 m=re.fullmatch(r"'SuffixIndex\.\w+' depends on axioms: \[([^\]]+)\]",row)
 if not m or not set(m[1].split(', ')) <= {'propext','Quot.sound','Classical.choice'}:raise RuntimeError(row)
PY
cat "$tmp"/*.txt
