#!/bin/sh
set -eu
cd "$(dirname "$0")"
: "${LEAN:?set LEAN to a local Lean 4.30 executable}"
python3 -B - <<'PY'
import os, subprocess, re
from pathlib import Path
p=Path('Bounded.lean')
src=p.read_text()
if re.search(r'\b(sorry|admit|axiom|unsafe|native_decide)\b',src):
    raise RuntimeError('unexpected source')
actual=subprocess.check_output([os.environ['LEAN'],'-j1',str(p)])
if actual!=Path('axioms.txt').read_bytes():raise RuntimeError('proof log mismatch')
theorems=re.findall('^theorem (\\w+)',src,re.M)
verified=[]
for line in actual.decode().splitlines():
    m=re.fullmatch(r"'BoundedIndex\.(\w+)' depends on axioms: \[([^\]]+)\]",line)
    if not m or not set(m[2].split(', ')) <= {'propext','Quot.sound','Classical.choice'}:
        raise RuntimeError('unverified dependency')
    verified.append(m[1])
if theorems!=verified or len(verified)!=9 or verified[-1]!='exactHistory':
    raise RuntimeError('incomplete proof coverage')
print('Lean BoundedIndex:',len(verified),'theorems')
PY
