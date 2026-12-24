"""Compare the integration implementation with an independent exhaustive oracle."""
from pathlib import Path
import csv,sys,timeit,statistics,hashlib
root=Path(__file__).resolve().parents[2]
src=root/'integration/replay_sizes.py'
raw=src.read_bytes()
if hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()!='9ca82685ad313aa271fd3f74d91b7a593ef77585':
    raise ValueError("verify the new implementation before changing the pin")
sys.path.insert(0,str(src.parent))
from replay_sizes import _two_bins

def oracle(x):
    hi=max(x)
    total,lo=min((sum(c if v<=c else hi for v in x),c) for c in set(x) if c<hi)
    return (lo,hi),total

with (root/'paper/data/cache.csv').open() as f:
    rows=list(csv.DictReader(f))
for design,width in [('circular',n) for n in [8,16,32,48]]+[('held_out',32)]:
    for target in 'AB':
        x=[int(r['raw_B']) for r in rows if (r['design'],int(r['cached_accounts']),r['target'])==(design,width,target)]
        if len(x)!=64 or oracle(x)!=_two_bins(x):raise ValueError('oracle mismatch')
        if (design,width,target)==('circular',32,'A') and oracle(x)!=((86339,98819),5962496):
            raise ValueError('paper mismatch')
        def timing(fn):
            return round(statistics.median(timeit.repeat(lambda:fn(x),number=100,repeat=7))*10000,3)
        print(design,width,target,*_two_bins(x),timing(oracle),timing(_two_bins))
