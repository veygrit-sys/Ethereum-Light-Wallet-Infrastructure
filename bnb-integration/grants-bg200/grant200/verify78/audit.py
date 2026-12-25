import csv,json,collections,hashlib,re,statistics
from pathlib import Path
assert __debug__
def tsv(name):return list(csv.DictReader(open(name),delimiter='\t'))
def get(name):return json.load(open(name))
def unique(rows):
 d={x['id']:x for x in rows}
 assert len(d)==len(rows)
 return d
tasks=unique(tsv('../tasks80.tsv'))
prior=unique(tsv('../round1/progress.tsv'))
assert tasks.keys()==prior.keys() and len(tasks)==80
wait={'B17':'Hardware quote and cold/warm runs unavailable','C20':'Independent clean environment replay pending'}
rows=unique([r for f in 'ABCD' for r in get(f+'/results.json')])
assert set('G200-'+i for i in [*rows,*wait])==set(tasks) and len(rows)==78
order=['BOUNDED_PASS','PARTIAL_PASS','WAIT_OSS']
ids=sorted(rows,key=lambda i:(order.index(prior['G200-'+i]['result']),prior['G200-'+i]['priority'],i))
assert [sum(prior['G200-'+i]['result']==s for i in ids) for s in order]==[45,32,1]
assert len(get('demo.json'))==2
for i in rows:
 r=rows[i];assert r['method'] and r['limit'] and r['status']=='PASS' and r['cases']>0
for f,n in [('B/formal.txt',4),('C/axioms.txt',5)]:
 a=Path(f).read_text()
 assert a.count('depends on axioms')==n and 'sorry' not in a and 'error:' not in a
 for names in re.findall(r'axioms: \[(.*?)\]',a):
  assert set(names.split(', '))<={'Quot.sound','Classical.choice','propext'}
assert Path('B/formal.txt').read_text().count("b'unsat")==3
for experiment in ['timings','varied']:
 p=get('performance/'+experiment+'.json')
 assert len(p['rows'])==72 and p['env']['reps']==12
 for s in p['summary']:
  assert s['differences']==s['referenceErrors']==0 and s['comparisons']==12*s['n']
  for k,v in s['stats'].items():
   a=[r for r in p['rows'] if r['n']==s['n'] and r['method']==k]
   assert len(a)==12 and not any(x['mismatches'] for x in a)
   times=[r['ms'] for r in a]
   assert statistics.median(times)==v['medianMs'] and max(times)==v['p95Ms'] and max(r['peakKiB'] for r in a)==v['maxRSSKiB']
assert get('performance/differential.json')['mismatches']==0
assert len(get('A/differences.json'))==4
budget=tsv('application/milestones.tsv')
assert sum(int(x['hours']) for x in budget)==2000 and sum(int(x['USD']) for x in budget)==200000
assert all(int(x['hours'])*int(x['USD_per_hour'])==int(x['USD']) for x in budget)
for name in ['AB','CD']:
 with open('ledger-'+name+'.tsv','w') as file:
  out=csv.writer(file,delimiter='\t',lineterminator='\n')
  out.writerow('id parent priority previous current cases reference qualification'.split())
  for i in [*ids,*wait]:
   if i[0] not in name:continue
   key='G200-'+i
   q=prior[key]
   out.writerow([key,q['parent'],q['priority'],q['result']]+(['OPEN',0,'-',wait[i]] if i in wait else ['FIXTURE_PASS',rows[i]['cases'],rows[i]['method'],rows[i]['limit']]))
for t in 'ABCD':
 print(t,len([i for i in ids if i.startswith(t)]),sum(rows[i]['cases'] for i in ids if i.startswith(t)))
print('FIXTURE_PASS',len(rows),'OPEN',list(wait),'check entries',sum(x['cases'] for x in rows.values()))
