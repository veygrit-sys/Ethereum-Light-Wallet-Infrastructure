#!/bin/sh
set -eu
cd "$(dirname "$0")"
: "${LEAN:?absolute path to Lean 4.30 required}"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export LEAN_PATH="$tmp"
sha256sum -c - <<'PINS'
c8d286e61c522cb256035765b790be39a13af8c7ebb25ee585915ec5c37e7a61  ../../../accelerated/formal/Bitmap.lean
8ad2c92702780bd6985e5edc02b9029a38ccc04819e02b29cca9068bc968107b  ../routing.h
PINS
(
 cd ../../../accelerated/formal
 "$LEAN" -j1 -o "$LEAN_PATH/Bitmap.olean" Bitmap.lean > "$LEAN_PATH/bitmap.log"
 cmp "$LEAN_PATH/bitmap.log" axioms.txt
)
"$LEAN" -j1 Shapes.lean > "$tmp/axioms.txt" || { cat "$tmp/axioms.txt"; exit 1; }
cmp "$tmp/axioms.txt" axioms.txt
python3 -B - <<'PY'
from pathlib import Path
import re
s=Path('Shapes.lean').read_text()
if re.search(r'\b(sorry|admit|axiom|unsafe|native_decide)\b',s):
    raise RuntimeError('unsupported source')
theorems=re.findall(r'^theorem (\w+)',s,re.M)
checked=[]
for line in Path('axioms.txt').read_text().splitlines():
    m=re.fullmatch(r"'Shapes\.(\w+)' depends on axioms: \[([^\]]+)\]",line)
    if not m or not set(m[2].split(', ')) <= {'propext','Quot.sound','Classical.choice'}:
        raise RuntimeError('unexpected dependency')
    checked.append(m[1])
if theorems!=checked or len(checked)!=19 or checked[-1]!='exactHistory':
    raise RuntimeError('incomplete proof log')
print('Lean Shapes:',len(checked),'theorems')
PY
