"""Validate full receipts before rendering or comparing. Never merge across runs."""
from pathlib import Path
import json,math,statistics
if not __debug__:raise RuntimeError('Enable assertions')
D=Path(__file__).resolve().parent
def audit(name,io_only):
 data=[json.loads(z) for z in (D/name).read_text().splitlines()]
 assert len(data)==(36 if io_only else 108)
 for amount in ['unit','varied']:
  for phase in (['io'] if io_only else ['core','io']):
   rows=[x for x in data if x['amountKind']==amount and x['includeIO']==phase]
   assert len({x['digest'] for x in rows})==1 and len(rows[0]['digest'])==64
   assert len({x['outputBytes'] for x in rows})==1
   assert all(x['rows']==x['accepted']==100000 and x['mismatches']==0 and x['idKind']=='decimal'
     and x['workload']=='all' and math.isfinite(x['ms']) and x['ms']>0 and x['peakKiB']>0 for x in rows)
   methods=['sdk','ts','wasm'] if phase=='core' else ['sdk-detailed','new','json']
   count=12 if phase=='core' else 6
   assert [x['method'] for x in rows]==[methods[(j+i)%3] for j in range(count) for i in range(3)]
   med={}
   for m in methods:
    a=[x for x in rows if x['method']==m]
    assert [x['pair'] for x in a]==list(range(count))
    t=[x['ms'] for x in a]
    med[m]=statistics.median(t)
    if __name__=='__main__':
     print(name,amount,phase,m,count,round(med[m],3),round(max(t),3),max(x['peakKiB'] for x in a),round(med[methods[0]]/med[m],3),sep=',')
 return data
def datasets():
 return [audit(n+'.ndjson',i>=2) for i,n in enumerate(['timings','repeat','optimized','optimized-repeat','wire','wire-repeat'])]
if __name__=='__main__':
 print('run,amount,contract,method,trials,median_ms,p95_ms,peak_KiB,ratio_to_first')
 datasets()
