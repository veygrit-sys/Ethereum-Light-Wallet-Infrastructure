"""Compare full JSON/ledger output hashes; only observed records are accepted."""
import json,pathlib,sys,statistics
p=pathlib.Path(sys.argv[1])
def load(n):return [json.loads(x) for x in (p/n).read_text().splitlines()]
full,bd,lazy=map(load,['million-results.jsonl','bounded-results.jsonl','lazy-results.jsonl'])
assert len(full)==8 and len(bd)==4 and len(lazy)==2
for i,name in enumerate(('ordinary','wide')):
 for j,task in enumerate(('json','ledger')):
  a,b=full[4*i+2*j:4*i+2*j+2];c=bd[2*i+j];vs=[a,b,c]+([lazy[i]] if j else [])
  assert all(v['count']==1000000 and v['task']==task for v in vs)
  assert len({v['sha256'] for v in vs})==1
  assert all(v['counts']==a['counts'] for v in vs)
  best=vs[-1]
  print(name,task,round(a['ms']/best['ms'],3),round(100*(1-best['peak_kib']/a['peak_kib']),3))
fair=load('fair-results.jsonl');assert len(fair)==18
for i in range(2):
 x=fair[9*i:9*i+9];assert len({z['sha256'] for z in x})==1 and all(z['count']==50000 for z in x)
for f,old,new,count,trials in [('integrated-results.jsonl','previous','cached',1024,5),('original-results.jsonl','original','cached',256,3)]:
 data=load(f)
 for name in ('ordinary','wide'):
  x=[v for v in data if v['profile']==name]
  assert len(x)==2*trials and len({v['sha256'] for v in x})==1 and all(v['rows']==count for v in x)
  a=[v['ms'] for v in x if v['mode']==old];b=[v['ms'] for v in x if v['mode']==new]
  print(name,f,statistics.median(a)/statistics.median(b),min(a)/max(b))
sig=load('signature-results.jsonl');assert len(sig)==6
for i,name in enumerate(('ordinary','wide')):
 a,b,c=sig[3*i:3*i+3];assert a['sha256']==b['sha256'] and c['rows']==1000000 and c['distinct']==128
 # The million signed SDK runs are repeated authorizations, not independent signatures.
 d=load('integrated-million-'+name+'.jsonl');assert len(d)==1 and d[0]['rows']==1000000 and d[0]['distinct']==128
 assert sum(d[0]['counts'].values())==1000000
 oracle=load('oracle-results.jsonl')[i];assert oracle['profile']==name and oracle['rows']==1000000 and oracle['sha256']==d[0]['sha256'] and oracle['counts']==d[0]['counts']
print('all recorded consistency checks passed')
