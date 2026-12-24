"""Offline cross-receipt test. Give pinned new repositories followed by old archive ROOT."""
from pathlib import Path
import csv,sys,hashlib,json,subprocess
from collections import Counter
if not __debug__:raise RuntimeError('enable assertions')
d=Path(__file__).resolve().parent
src,raw=map(lambda p:Path(p).resolve(),sys.argv[1:])
r=json.loads((d/'receipt.json').read_text())
def lines(p):
 with p.open() as f:return list(csv.DictReader(f,delimiter='\t'))
seen=set();tests=set()
for g in r['upstream']:
 for e in g['files']:
  p=src/g['repo']/e['path']
  assert p not in seen and p.resolve().is_relative_to(src)
  seen.add(p)
  b=p.read_bytes()
  assert hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==e['blob'],p
  if p.name.startswith('EX') and p.suffix=='.json':
   assert json.loads(b)['id']==p.stem and p.stem not in tests
   tests.add(p.stem)
assert len(r['baseline']['sources'])==len(r['baseline']['checks'])==3
for a,b in zip(r['baseline']['sources'],r['baseline']['checks']):
 assert a['id']==b['id'] and a['blob']==b['pinned']==b['main']
assert sum(x['checked'] for x in r['earlier'] if x['differences']==[])==40
c=src/'Ethereum-research/research/ex1000/unification/18'
original={row['id']:row['state'] for row in lines(raw/'Ethereum-research/research/ex1000/progress.tsv')}
old={x['id'] for x in lines(raw/'snapshot29.tsv')}
assert len(old)==29 and not tests&old
assert Counter(original.values())==dict(proved=397,bounded=412,refuted=191)
bounded={k for k,v in original.items() if v=='bounded'}
mapped=lines(d/'coverage-merged.tsv')
assert len(mapped)==len(old)+len(tests) and all(x['status']=='bounded_mapped' for x in mapped)
assert {x['id'] for x in mapped}==old|tests
remaining={x['id'] for x in lines(c/'remaining.tsv')}
assert (bounded-remaining)==old|tests and len(bounded)==len(mapped)+len(remaining)
assert tests=={x['id'] for x in lines(c/'bridges.tsv')}
for test,args in [('test_archive.py',['replay.jsonl']),('reconcile.py',['replay.jsonl','seed104729.jsonl'])]:
 subprocess.run([sys.executable,'-B',str(c/test),str(raw),*[str(d/a) for a in args]],check=True)
gate=json.loads((d/'gate.json').read_text())
assert gate['lean']['status']==gate['cadical']['status']=='passed'
assert list(sorted(gate['smt'].values()))==['sat','unsat','unsat']
ax=(d/'axioms.log').read_text().splitlines()
assert len(ax)==5 and all(x.startswith('rejected ') for x in ax[:-1])
assert json.loads(ax[-1])['total']==sum(len(p.read_text().splitlines()) for p in c.glob('*.log'))
print(json.dumps(dict(files=len(seen),original=len(original),bounded=len(bounded),matched=len(mapped),new=len(tests),pending=len(remaining),pass_offline=True)))
assert sum(t['submission_blobs'] for t in r['final_trees'] if not t['drift'])==len(seen)
assert sum(t['baseline_blobs'] for t in r['final_trees'])==3
assert Counter(x['type'] for x in lines(c/'bridges.tsv'))==dict(conditional=45,known_corollary=19,measurement=2)
assert r['counts']['first_pending']==min(remaining) and len(remaining)==r['counts']['pending']
assert len(mapped)==r['counts']['merged'] and len(tests)==r['counts']['new_individually_reviewed']
import statistics
for v in [p for p in seen if p.name=='bench.json']:
 b=json.loads(v.read_bytes())
 for run in b.get('runs',[b]):
  for k,x in run['methods'].items():
   assert x['median_ns']==statistics.median(x['ns']) and min(x['ns'])>0
   peaks=x['peak_traced_bytes']
   assert min(peaks if isinstance(peaks,list) else [peaks])>0
print('Bench medians, final trees, counts and next position checked')
