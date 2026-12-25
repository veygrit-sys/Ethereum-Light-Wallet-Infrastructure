"""Recompute every table from pinned logs. Standard library, Python >=3.10."""
from measure import HERE,SOURCE,preflight
import hashlib,collections,json,statistics,csv,itertools,math
if not __debug__:raise SystemExit('run with assertions enabled')
methods=['upstream','local','optimized']
def aggregate(rows):
 assert len(rows)==36
 groups={}
 for r in rows:
  assert math.isfinite(float(r['ms'])) and float(r['ms'])>0
  k=int(r['rep']),int(r['order'])
  assert k not in groups
  groups[k]=r
 suites=[[groups[rep,j] for j in range(3)] for rep in range(12)]
 assert collections.Counter(tuple(x['method'] for x in a) for a in suites)=={p:2 for p in itertools.permutations(methods)}
 cols=[([float(x['ms']) for x in rows if x['method']==m],max(int(x.get('peak_KiB',x.get('peakKiB'))) for x in rows if x['method']==m)) for m in methods]
 wins=sum(int(y['optimized']<y['upstream']) for y in [{x['method']:float(x['ms']) for x in a} for a in suites])
 med,p95,rss=zip(*[(statistics.median(u),max(u),r) for u,r in cols])
 return med,p95,rss,wins
def check():
 preflight()
 summary=[]
 for amt,file in [('unit','timings'),('varied','varied')]:
  raw=json.loads((SOURCE/f'performance/{file}.json').read_text())
  assert len(raw['rows'])==72
  for s in raw['summary']:
   n=s['n'];accepted=n//2 if amt=='unit' else n
   rows=[r for r in raw['rows'] if r['n']==n]
   assert all(r['mismatches']==0 for r in rows)
   assert s['verdictSha256']==hashlib.sha256(b'\1'*accepted+b'\0'*(n-accepted)).hexdigest()
   med,high,rss,wins=aggregate(rows)
   for i,m in enumerate(methods):
    stats=s['stats'][m]
    assert (med[i],high[i],rss[i])==(stats['medianMs'],stats['p95Ms'],stats['maxRSSKiB'])
   summary.append(['prior',amt,n,accepted,*med,*high,*rss,wins])
 runs=list(csv.DictReader((HERE/'trials.csv').open()))
 assert len(runs)==144 and all(r['position_errors']=='0' for r in runs)
 for a in ('unit','varied'):
  for accepted in (100000,50000):
   rows=[r for r in runs if r['amount']==a and int(r['accepted'])==accepted]
   assert collections.Counter(int(r['block']) for r in rows)=={k:9 for k in range(4)}
   med,high,rss,wins=aggregate(rows)
   summary.append(['cross',a,100000,accepted,*med,*high,*rss,wins])
 ledger=sum([list(csv.DictReader((SOURCE/f'ledger-{f}.tsv').open(),delimiter='\t')) for f in ['AB','CD']],[])
 assert len(set(r['id'] for r in ledger))==len(ledger)==80
 assert sum(r['current']=='FIXTURE_PASS' for r in ledger)==78
 assert {r['id'] for r in ledger if r['current']=='OPEN'}=={'G200-B17','G200-C20'}
 assert sum(int(r['cases']) for r in ledger)==5686
 return summary
if __name__=='__main__':
 import io,sys
 s=io.StringIO();out=csv.writer(s,lineterminator='\n')
 out.writerow(['series','amount','N','accepted']+[k+'_'+m for k in ['median_ms','p95_ms','peak_KiB'] for m in methods]+['faster_pairs'])
 out.writerows(check())
 if sys.argv[1:]==['--print']:print(s.getvalue(),end='')
 else:
  assert (HERE/'summary.csv').read_text()==s.getvalue()
  print('OK: 144 prior + 144 crossed observations, 8 table rows, 78 scoped criteria')
