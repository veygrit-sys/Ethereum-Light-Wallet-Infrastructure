"""Full panel, paired intake to rename. Cross-check MAD and wall time separately."""
from pathlib import Path
import sys,csv,statistics,subprocess
from decimal import Decimal as D
from collections import Counter
if not __debug__:raise RuntimeError('Assertions required')
here=Path(__file__).resolve().parent
result=subprocess.check_output([sys.executable,'-B',str(here.parent/'audit.py')])
assert result==(here.parent/'audit.csv').read_bytes()
gates={(r['case'],r['method']):r for r in csv.DictReader(result.decode().splitlines()) if r['study']=='E'}
data=list(csv.DictReader((here/'observations.csv').open()))
summary={(r['case'],r['method'],r['round']):r for r in csv.DictReader((here/'results.csv').open())}
assert len(data)==1344 and len(summary)==112 and len(gates)==42
times=statistics.median
out=csv.writer(sys.stdout,lineterminator='\n')
out.writerow('case round sdk_ms ahead_ms p95_ms mad_ms ratio wins20 sdk_rss_KiB ahead_rss_KiB saved_pct wall_ratio stable20 rss90'.split())
for k in dict.fromkeys(r['case'] for r in data):
    for n in ('1','2'):
        pair={}
        for method in ('sdk','pool','steady','ahead'):
            values=[r for r in data if r['case']==k and r['method']==method and r['round']==n]
            r=summary[k,method,n]
            ms=[D(x['ms']) for x in values]
            wall=[D(x['wall_ms']) for x in values]
            peak=max(int(x['rss_KiB']) for x in values)
            assert len(values)==12 and all(a<=b for a,b in zip(ms,wall))
            MAD=times(abs(t-times(ms)) for t in ms)
            assert all(abs(D(r[key])-v)<=D('0.00000051') for key,v in [('ms',times(ms)),('wall_ms',times(wall)),('p95',max(ms)),('mad',MAD)])
            assert peak==int(r['rss_KiB'])
            pair[method]=times(ms),times(wall),peak,ms,r
        x,w,a,sx,_=pair['sdk']
        y,z,b,sy,r=pair['ahead']
        wins=sum(u>=20*v for u,v in zip(sx,sy))
        assert wins==int(gates[k,'ahead']['wins'+n])
        out.writerow([k,n,f'{x:.4f}',f'{y:.4f}',r['p95'],r['mad'],f'{x/y:.4f}',wins,a,b,
                      f'{100*(1-b/a):.4f}',f'{w/z:.4f}',int(wins>=11 and x>=20*y),int(10*b<=a)])
