#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
# Archived D was run before adding one out-of-memory guard.
python3 -B - <<'PY'
import hashlib
from pathlib import Path
payload=Path("overlap/ahead.h").read_bytes()
guard=b' if(!ids.numeric.bits)return 2; // allocation guard added after study D\n'
assert payload.count(guard)==1
assert hashlib.sha256(payload.replace(guard,b'')).hexdigest()==Path('overlap/measured.sha256').read_text().split()[0]
PY
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python3 -B - "$tmp" <<'PY'
from pathlib import Path
import sys
from overlap.build import generate
generate(Path(sys.argv[1]),'ahead')
PY
cat >"$tmp/fail.cpp" <<'CPP'
#include <cstddef>
extern "C" void *__real_calloc(std::size_t,std::size_t);
extern "C" void *__wrap_calloc(std::size_t n,std::size_t s){
 if(n==(1u<<23)&&s==1)return nullptr;
 return __real_calloc(n,s);
}
CPP
g++ -std=c++17 -pthread -O2 -DBUDGET_TRANSFER -Ioverlap -I. -I.. "$tmp/review.cpp" "$tmp/fail.cpp" -Wl,--wrap=calloc -o "$tmp/oom"
python3 -B - "$tmp" <<'PY'
import subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path('../..').resolve()))
import fixtures
d=Path(sys.argv[1])
p,rows=fixtures.fixture('combined','varied',10000)
src=d/'input'
src.write_bytes(fixtures.pack(dict(p=p,rows=rows)))
assert src.stat().st_size>1<<20
target=d/'target'
target.write_bytes(b'unchanged')
assert subprocess.run([d/'oom',src,target],timeout=15).returncode==2
assert target.read_bytes()==b'unchanged' and not list(d.glob('*.stage.*'))
print('No output after allocation failure')
PY
