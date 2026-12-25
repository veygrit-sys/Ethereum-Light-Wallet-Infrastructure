#!/bin/sh
set -eu
cd "$(dirname "$0")"
: "${LEAN:?absolute path to Lean 4.30 required}"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
nice -n 18 "$LEAN" -j1 Ordered.lean >"$tmp/log" || { cat "$tmp/log"; exit 1; }
cmp "$tmp/log" axioms.txt
python3 -B - <<'PY'
import re
from pathlib import Path
s=Path('Ordered.lean').read_text()
if re.search(r'\b(sorry|admit|axiom|unsafe|native_decide)\b',s):
    raise RuntimeError('unsupported source')
names=re.findall(r'^theorem (\w+)',s,re.M)
checked=[]
for line in Path('axioms.txt').read_text().splitlines():
    m=re.fullmatch(r"'Ordered\.(\w+)' (?:does not depend on any axioms|depends on axioms: \[([^\]]+)\])",line)
    if not m or m[2] and not set(m[2].split(', ')) <= {'propext','Quot.sound','Classical.choice'}:
        raise RuntimeError('unexpected dependency')
    checked.append(m[1])
if names!=checked or len(names)!=8 or names[-1]!='replyCount':
    raise RuntimeError('incomplete proof log')
print('Lean Ordered:',len(names),'theorems')
PY
