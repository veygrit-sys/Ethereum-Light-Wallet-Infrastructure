"""Verify balance and compute per-condition distributions from individual times."""
import csv,statistics,math,collections,sys
from pathlib import Path
def report(path):
 assert __debug__
 rows=list(csv.DictReader(Path(path).open()))
 assert len(rows)==128
 out=[]
 for ids,r in [('decimal',12),('opaque',4)]:
  for a in ['unit','varied']:
   group=[x for x in rows if x['amount']==a and x['ids']==ids]
   assert len(group)==r*4
   times={}
   for m in ['upstream','optimized','detailed','compact']:
    checks=[x for x in group if x['method']==m]
    assert len(checks)==r
    assert collections.Counter(int(x['order']) for x in checks)=={i:r//4 for i in range(4)}
    samples={int(x['rep']):float(x['ms']) for x in checks}
    assert set(samples)==set(range(r)) and all(int(x['errors'])==0 and math.isfinite(float(x['ms'])) and float(x['ms'])>0 for x in checks)
    times[m]=samples
    med=statistics.median(samples.values())
    ratio=med/statistics.median(times['upstream'].values())
    out.append([ids,a,m,r,round(med,4),round(max(samples.values()),4),max(int(x['peakKiB']) for x in checks),sum(samples[i]<times['upstream'][i] for i in samples),round(ratio,5)])
   for rep in range(r):
    assert sorted(int(x['order']) for x in group if int(x['rep'])==rep)==list(range(4))
 return out
if __name__=='__main__':
 w=csv.writer(sys.stdout,lineterminator='\n')
 w.writerow(['IDs','amount','method','n','median_ms','max_ms','peak_KiB','wins_vs_SDK','median_vs_SDK'])
 w.writerows(report('measurements.csv'))
