"""Offline integration checks with an independent arbitrary-precision oracle."""
import os
from pathlib import Path
import subprocess
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import fixtures
from pipeline.steady import build

if not __debug__:
    raise RuntimeError('checks require Python assertions')
work=Path(sys.argv[1]).resolve()
build.generate(work,'steady')
src=work/'request'
dst=work/'output'
def review(path,status):
    for exe in ('steady','pace','two','buckets','ahead','ahead_exact'):
        if not (work/exe).exists():raise RuntimeError(exe)
        result=subprocess.run([work/exe,src,path],timeout=30,stdout=subprocess.DEVNULL)
        assert result.returncode==status,(result.returncode,status)
        if not status:
            assert path.read_bytes()==fixtures.pack(expected)
        assert not list(work.glob('*.stage.*'))

# A long borrowed range, then many isolated acceptances interrupted by holds.
# Make the first key nonnumeric to enter mixed routing. Repeat keys from the
# middle after the scanner has passed the 11 MiB page-release threshold.
p,rows=fixtures.fixture('wide','varied',70000)
p['recipients']=['m','a','b','c']
prefix=['伝票','z','z0','z00','b\\','e\u0301','é','\n','a"','\x00','Π','ｘ','x','Y']
for i,row in enumerate(rows):
    row['id']=prefix[i%len(prefix)]+str(i)+'-1'
    row['recipient']=p['recipients'][i%4]
    if i>=18000 and i%5==2:
        row['recipient']='hold'
    if i>=18000 and i%13==4:
        row['id']=rows[i-1]['id']
rows[0]['id']='多言語'
for i in range(20000,33000,17):
    rows.append(dict(rows[i],recipient='m',units='1'))
request=fixtures.pack(dict(p=p,rows=rows))
assert len(request)>11*(1<<20)
src.write_bytes(request)
expected,counts=fixtures.oracle(p,rows)
assert counts['accept'] and counts['policy'] and counts['replay']
review(dst,0)
assert dst.read_bytes()==fixtures.pack(expected)
os.link(src,work/'alias')
review(work/'alias',2)
assert src.read_bytes()==request
(work/'folder').mkdir()
review(work/'folder',2)
assert (work/'folder').is_dir() and src.read_bytes()==request
print(len(rows),'rows, byte-identical, hardlink and failed rename verified',dict(counts))
