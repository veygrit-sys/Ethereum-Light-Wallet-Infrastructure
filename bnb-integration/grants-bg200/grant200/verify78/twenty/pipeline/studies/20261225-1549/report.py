from collections import defaultdict
import json
from pathlib import Path
from statistics import median
import sys

root=Path(sys.argv[1])
groups=defaultdict(dict)
orders=defaultdict(set)
for l in (root/'paired.jsonl').read_text().splitlines():
    r=json.loads(l)
    key=r['case'],r['round']
    p=groups[key].setdefault(r['pair'],{})
    assert r['method'] not in p
    p[r['method']]=r
out=[]
for (case,n), rows in sorted(groups.items()):
    assert set(rows)==set(range(1,13))
    group=list(rows.values())
    for p in group:
        key=tuple(x['method'] for x in sorted(p.values(),key=lambda x:x['position']))
        assert len(key)==4
        orders[case].add(key)
        assert len({x['sha256'] for x in p.values()})==1
    for m in ('sdk','baseline','short','long'):
        times=[p[m]['ms'] for p in group]
        sdk=[p['sdk']['ms'] for p in group]
        peak=max(p[m]['rss_KiB'] for p in group)
        baseline=max(p['sdk']['rss_KiB'] for p in group)
        ratio=median(sdk)/median(times)
        wins=sum(b>=20*x for b,x in zip(sdk,times,strict=True))
        out.append(dict(case=case,round=n,method=m,median_ms=median(times),p95_ms=max(times),
                        ratio=ratio,wins=wins,rss_KiB=peak,stable=ratio>=20 and wins>=11,
                        memory_halved=2*peak<=baseline))
assert all(len(v)==24 for v in orders.values())
profile=defaultdict(list)
for l in (root/'profile.jsonl').read_text().splitlines():
    r=json.loads(l);profile[r['case']].append(r)
assert all(len(v)==5 for v in profile.values())
print(json.dumps(dict(paired=out,profile={k:{f:median(x[f] for x in v)
   for f in ('ms','producer_wait','formatter_wait','sink','utf8','lookup')}
   for k,v in profile.items()}),indent=2))
