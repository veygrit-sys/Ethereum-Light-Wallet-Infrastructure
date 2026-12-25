#!/bin/sh
set -eu
cd "$(dirname "$0")"
: "${LEAN:?set LEAN to a local absolute Lean 4.30 executable}"
export LEAN
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export LEAN_PATH="$tmp"
echo '4eaa5a2e7983b052b2748f2aa99558d00ed48bd8a9a3aa4d5bcd4ed425f968c1  ../../formal/Review.lean' | sha256sum -c - >/dev/null
(cd ../../formal && "$LEAN" -j2 -o "$tmp/Review.olean" Review.lean > "$tmp/prior" && cmp "$tmp/prior" axioms.txt)
"$LEAN" -j2 -o "$tmp/Index.olean" Index.lean > "$tmp/fresh"
cmp "$tmp/fresh" axioms.txt
echo 'c8d286e61c522cb256035765b790be39a13af8c7ebb25ee585915ec5c37e7a61  ../../accelerated/formal/Bitmap.lean' | sha256sum -c - >/dev/null
(cd ../../accelerated/formal && "$LEAN" -j2 -o "$tmp/Bitmap.olean" Bitmap.lean > "$tmp/numeric" && cmp "$tmp/numeric" axioms.txt)
"$LEAN" -j2 -o "$tmp/Hybrid.olean" Hybrid.lean > "$tmp/hybrid" || { cat "$tmp/hybrid"; exit 1; }
cmp "$tmp/hybrid" hybrid-axioms.txt
"$LEAN" -j2 Digits.lean > "$tmp/decimal"
cmp "$tmp/decimal" digit-axioms.txt
python3 -B - <<'PY'
from pathlib import Path
import re
for file,ns,report,last in [
    ("Index.lean","ExactIndex","axioms.txt","publishedHistory"),
    ("Digits.lean","DecimalLane","digit-axioms.txt","limbExact"),
    ("Hybrid.lean","Hybrid","hybrid-axioms.txt","publishedBytes")]:
    src=Path(file).read_text()
    if re.search(r"\b(sorry|admit|axiom|unsafe|native_decide)\b",src):
        raise RuntimeError("unsupported proof source")
    names = re.findall(r"^theorem (\w+)",src,re.M)
    actual = []
    for line in Path(report).read_text().splitlines():
        m=re.fullmatch(rf"'{ns}\.(\w+)' (?:does not depend on any axioms|depends on axioms: \[([^\]]+)\])",line)
        if not m or m[2] and not set(m[2].split(", ")) <= {"propext","Classical.choice","Quot.sound"}:
            raise RuntimeError(line)
        actual.append(m[1])
    if actual!=names or last not in names:
        raise RuntimeError("unverified declaration")
    print(f"Lean {ns}: {len(names)} theorems")
PY
g++ -std=c++17 -Wall -Wextra -Werror -O3 trace.cpp -o "$tmp/trace"
python3 -B cross.py "$tmp/trace" > "$tmp/cross"
cmp "$tmp/cross" cross.json
cat "$tmp/cross"
