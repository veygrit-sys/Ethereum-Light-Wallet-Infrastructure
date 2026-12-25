from collections import defaultdict
import json
from pathlib import Path
from statistics import median
import sys

root = Path(sys.argv[1])
groups = defaultdict(dict)
for line in (root/'paired.jsonl').read_text().splitlines():
    r = json.loads(line)
    group = groups[r['round'],r['case']]
    methods = group.setdefault(r['pair'], {})
    assert r['method'] not in methods
    methods[r['method']] = r
out = []
for (round_num, case), grouped in sorted(groups.items()):
    assert set(grouped) == set(range(1,13))
    rows = list(grouped.values())
    methods = {k:[d[k] for d in rows] for k in ('sdk','chunk128','chunk512')}
    assert all(len({r['responseSHA'] for r in d.values()}) == 1 for d in rows)
    base = methods['sdk']
    for method,samples in methods.items():
        mid = median(s['ms'] for s in samples)
        ratio = median(s['ms'] for s in base)/mid
        above = sum(b['ms'] >= 20*s['ms'] for b,s in zip(base,samples,strict=True))
        peak = max(s['rss_KiB'] for s in samples)
        base_peak = max(s['rss_KiB'] for s in base)
        out.append(dict(round=round_num, case=case, method=method, median_ms=mid,
                        p95_ms=max(s['ms'] for s in samples), rss_KiB=peak,
                        speed=ratio, pairs20=above, stable=ratio>=20 and above>=11,
                        memory_halved=2*peak<=base_peak))
profiles = defaultdict(list)
for line in (root/'profile.jsonl').read_text().splitlines():
    r = json.loads(line)
    profiles[r['case']].append(r)
phase = {k:{s:median(r[s] for r in v) for s in ('ms','review_ms','sink_ms','publish_ms','sink_calls')}
         for k,v in sorted(profiles.items())}
print(json.dumps(dict(paired=out, phase=phase), indent=2))
