from pathlib import Path
import csv,statistics,sys
if not __debug__: raise SystemExit("enable assertions")
rows=list(csv.DictReader(Path(sys.argv[1] if len(sys.argv)>1 else Path(__file__).with_name('results.csv')).open()))
assert len(rows)==72
for p in range(3):
    obs=[r for r in rows if int(r['profile'])==p]
    assert len(obs)==24
    for i,r in enumerate(obs):
        assert int(r['pair'])==i+1 and r['first']==['new','prior'][i%2]
        assert int(r['table_bytes'])==1280064 and int(r['spill_keys'])>=0
        assert min(int(r['prior_ns']),int(r['new_ns']))>0
    a,b=(statistics.median(int(r[k]) for r in obs)/1e6 for k in ['prior_ns','new_ns'])
    wins=sum(int(r['prior_ns'])>int(r['new_ns']) for r in obs)
    assert len({r['spill_keys'] for r in obs})==1
    print(p,round(a,4),round(b,4),round(a/b,3),wins,obs[0]['spill_keys'])
