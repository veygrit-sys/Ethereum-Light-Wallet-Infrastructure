#!/bin/sh
set -eu
cd "$(dirname "$0")"
: "${LEAN:?absolute path to a Lean 4.30 executable required}"
export LEAN
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export LEAN_PATH="$tmp"
sh dependencies.sh
"$LEAN" -j1 -o "$tmp/Ranges.olean" Ranges.lean > "$tmp/axioms.txt" || { cat "$tmp/axioms.txt"; exit 1; }
cmp "$tmp/axioms.txt" axioms.txt
python3 -B - <<'PY'
from pathlib import Path
import re
src = Path('Ranges.lean').read_text()
if re.search(r"\b(sorry|admit|axiom|unsafe|native_decide)\b",src):
    raise RuntimeError('unsupported proof source')
names = re.findall(r"^theorem (\w+)",src,re.M)
actual = []
for line in Path('axioms.txt').read_text().splitlines():
    m = re.fullmatch(r"'Ranges\.(\w+)' (?:does not depend on any axioms|depends on axioms: \[([^\]]+)\])",line)
    if not m or m[2] and not set(m[2].split(', ')) <= {'propext','Classical.choice','Quot.sound'}:
        raise RuntimeError(line)
    actual.append(m[1])
if actual!=names or len(names)!=20 or names[-1]!='packedBytes':
    raise RuntimeError('unverified declaration')
print(f'Lean Ranges: {len(names)} theorems')
PY
g++ -std=c++17 -Wall -Wextra -Werror -O2 trace.cpp -o "$tmp/trace"
python3 -B cross.py "$tmp/trace" >"$tmp/result"
cmp "$tmp/result" cross.json
cat "$tmp/result"
# Exercise the actual compact recorder in the generated mixed-ID scan too.
python3 -B - "$tmp" <<'PY'
from pathlib import Path
import sys
sys.path.insert(0,str(Path('..').resolve()))
import build
build.generate(Path(sys.argv[1]),'steady')
PY
g++ -std=c++17 -Wall -Wextra -Werror -O2 -DSTEADY_TRACE -I"$tmp" -I.. -I../.. trace.cpp -o "$tmp/generated"
python3 -B cross.py "$tmp/generated" >"$tmp/direct"
cmp "$tmp/direct" cross.json
echo 'Generated scanner, compact endpoints and Lean traces match'
