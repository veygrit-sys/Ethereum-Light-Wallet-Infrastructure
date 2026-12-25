#!/bin/sh
set -eu
cd "$(dirname "$0")"
: "${LEAN:?set LEAN to the absolute path of the pinned lean binary}"
export LEAN
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python3 -B precheck.py >"$tmp/precheck.txt"
diff -u precheck.txt "$tmp/precheck.txt"
"$LEAN" -j2 Review.lean >"$tmp/axioms.txt"
"$LEAN" -j2 Borrow.lean >"$tmp/borrow-axioms.txt"
for f in axioms.txt borrow-axioms.txt; do
  diff -u "$f" "$tmp/$f"
done
python3 -B - <<'PY'
from pathlib import Path
import re
for file,n in [('axioms.txt',12),('borrow-axioms.txt',7)]:
 rows=Path(file).read_text().splitlines()
 if len(rows)!=n:raise RuntimeError(file)
 for line in rows:
  m=re.fullmatch(r"'[\w.]+' depends on axioms: \[([^\]]+)\]",line)
  if not m or not set(m[1].split(', ')) <= {'propext','Quot.sound','Classical.choice'}:raise RuntimeError(line)
PY
if [ -z "${REVIEW:-}" ]; then
  REVIEW="$tmp/review"
  sh ../native/build.sh "$REVIEW"
fi
export REVIEW
node cross.mjs >"$tmp/cross.txt"
diff -u cross.txt "$tmp/cross.txt"
cat "$tmp/precheck.txt" "$tmp/axioms.txt" "$tmp/borrow-axioms.txt" "$tmp/cross.txt"
