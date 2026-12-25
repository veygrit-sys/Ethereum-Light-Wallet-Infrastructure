"""Reject missing trials, mismatched paired sizes or incomplete source records."""
from run import D,pin
import json,statistics,math,sys
if not __debug__:raise RuntimeError('Run with assertions enabled')
a=json.loads((D/'sdk.json').read_text() if len(sys.argv)==1 else open(sys.argv[1]).read().strip().splitlines()[-1])
assert a['source']==pin and len(a['raw'])==88
for stage in ['core','io']:
 for k in ['unit','varied']:
  groups={}
  for method in (['sdk'] if stage=='core' else [])+['sdk-detailed','new']:
   rows=[r for r in a['raw'] if (r['includeIO'],r['amountKind'],r['method'])==(stage,k,method)]
   assert sorted(r['pair'] for r in rows)==list(range(12 if stage=='core' else 4))
   assert all(r['rows']==r['accepted']==100000 and r['mismatches']==0 and r['workload']=='all' and r['idKind']=='decimal' for r in rows)
   assert all(r['peakKiB']>0 and math.isfinite(r['ms']) and r['ms']>0 for r in rows)
   assert all((r['outputBytes'] is None if stage=='core' else r['outputBytes']>0) for r in rows)
   groups[method]=sorted(rows,key=lambda r:r['pair'])
   print(stage,k,method,'median_ms',round(statistics.median(r['ms'] for r in rows),3),'p95_ms',round(max(r['ms'] for r in rows),3),'peak_KiB',max(r['peakKiB'] for r in rows))
  for m in groups:
   if m=='new':continue
   pairs=list(zip(groups[m],groups['new']))
   assert all(x['outputBytes']==y['outputBytes'] for x,y in pairs)
   print('candidate wins vs',m,sum(x['ms']>y['ms'] for x,y in pairs),'/',len(pairs))
print('Verified 88 worker receipts. Output equality is checked by each worker before emission.')
