"""Offline typed fixtures. Run in nym220/. Python 3.10+."""
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
import csv,json,math,time,statistics
from pathlib import Path
sdk=json.load(open('sdk-results.json'))
def enc(v):return json.dumps(v,separators=(',',':'),ensure_ascii=False).encode()
def fixture(m,i):
 b=i>=8;j=i%8;t=j*10+int(b)*9
 # Raw input, candidate, independently specified target, local candidate decoder.
 if m=='02-01':
  n=(2,2,5)[j%3]
  return (1+j%n if b else n),5,not b,None
 if m=='02-02':
  x=5*j+(4 if b else 0);y=5*math.ceil(x/5)
  return x,y,x<=24,y<=24
 if m=='02-03':
  x=512*(j+1)+int(b);y=(x+511)//512
  return x,y,x<=2048,y<=4
 if m=='02-04':
  ip=None if b else '192.0.2.'+str(1+j%3)
  same=None if b else ip=='192.0.2.1'
  return ip,same,None if b else j%3!=0,None if b else not same
 if m=='02-05':
  host=('unknown' if b else 'rpc')+str(j)+'.invalid'
  code={f'rpc{k}.invalid':k for k in range(8)}.get(host)
  return host,code,not b,code is not None
 if m=='02-06':
  x=10*j+int(b)*9;y=10*math.ceil(x/10)
  return x,y,x+(2 if b else 1)<=51,y+1<=51
 if m=='02-07':
  x=64*j+int(b)*2;y=x//64*64
  return x,y,y<=x-(3 if b else 0),True
 if m=='02-08':
  url=f'https://site.invalid/read/{j}'+('?next=other' if b else '')
  return url,j%2,not b,True
 if m=='02-09':
  return f'device-{j}',(1103515245*i+12345)%2147483648,not b,True
 if m=='02-10':
  x=list(range(10+j,26+j));x[-4:]=[20000]*4 if b else x[-4:]
  y=sorted(x)[15]
  return x,y,sum(v<=30 for v in x)>=16,y<=30
 if m=='09-03':
  history=[True,True,not b]
  return history,history[1],history[2],history[1]
 if m=='10-05':
  logs=[(k,j) for k in range(3-int(b))]
  return logs,dict(Counter(k for k,_ in logs)),len(logs)==3,len(set(k for k,_ in logs))==3
 raise ValueError(m)
def latency(rows,workers):
 def op(v):
  i,x=v;start=time.perf_counter_ns()
  # Serialize the same candidate query and local decision in both modes.
  buf=enc([i,x[1],x[3]])
  assert json.loads(buf)[0]==i
  return (start,time.perf_counter_ns(),len(buf))
 runs=[];peaks=[];late=0
 with ThreadPoolExecutor(max_workers=workers) as pool:
  for r in range(31):
   t=time.perf_counter_ns();z=list(pool.map(op,enumerate(rows)))
   if not r:continue
   events=[];live=peak=0
   for a,b,n in z:
    runs.append(b-t);late+=int(b-t>20_000_000_000)
    events.extend([(a,n),(b,-n)])
   for _,n in sorted(events):live+=n;peak=max(peak,live)
   peaks.append(peak)
 return dict(p95_ns=sorted(runs)[math.ceil(.95*len(runs))-1],payload_bound=max(peaks),over20s=late,n=len(runs))
def stats(v):
 c=Counter(v);return [len(c),min(c.values()),sum(n==1 for n in c.values())]
def wire(i,x,y):
 a=enc({'id':i,'query':x});b=enc({'id':i,'value':y})
 return len(a)+len(b),len(a)+len(b)-len(enc(x))-len(enc(y))
def stop(m):
 # Fail at each stage before send. A failed attempt is not a completed send.
 steps={'02-01':5,'02-02':2,'02-03':2,'02-04':1,'02-05':1,'02-06':3,'02-07':3,'02-08':2,'02-09':1,'02-10':3}[m]
 events=[]
 for cut in range(steps):
  log=[];ok=False
  for j in range(steps):
   log.append(('attempt',j))
   if j==cut:break
   log.append(('protected',j))
  else:ok=True
  assert not ok and len(log)==2*cut+1
  events.append([cut,1+cut,0,int(ok)])
 return events
qs=[r for r in csv.DictReader(open('../questions.tsv'),delimiter='\t') if r['queue']=='Nym-first']
pilot=json.load(open('../pilot.json'));assert pilot['faults']==36
answers={};bench={};fixtures={}
for m in sorted({r['id'][4:9] for r in qs}):
 data=[fixture(m,i) for i in range(16)];fixtures[m]=data
 raw,alt,truth,dec=zip(*data);C=list(map(enc,alt));R=list(map(enc,raw))
 pairs=list(combinations(range(16),2))
 groups=defaultdict(set)
 for c,t in zip(C,truth):groups[c].add(t)
 conflict=[(i,j) for i,j in pairs if C[i]==C[j] and truth[i]!=truth[j]]
 assert len(conflict)==sum(n*(n-1)//2 for n in Counter(C).values())-sum(n*(n-1)//2 for n in Counter(zip(C,truth)).values())
 wrong=[i for i,v in enumerate(dec) if v!=None and v!=truth[i]]
 holds=[i for i,v in enumerate(dec) if v is None]
 one=dict(wrong=wrong,hold=holds,correct=16-len(wrong)-len(holds),oracle_reference=True)
 two=dict(raw=stats(R),alt=stats(C))
 if m=='02-01':
  one=dict(sdk_faults=pilot['faults'],sequences=len(pilot['traces']),later_calls=0)
  two=dict(bits=[pilot['frontier'][i]['bits'] for i in [0,4]],extra_total=6)
 sizes=[[wire(i,x,t) for i,x in enumerate(v)] for v in (raw,alt) for t in [True]]
 # same acknowledgement on both sides
 dif=[b[0]-a[0] for a,b in zip(*sizes)]
 three=dict(bytes=[sum(n for n,_ in l) for l in sizes],fixed=sum(n for _,n in sizes[0]),max_delta=max(dif),at=dif.index(max(dif)))
 if m=='02-01':
  three['sdk_bytes']={k:sum(r[k]['bytes'] for r in sdk) for k in ('direct','naive','exact')}
  three['max_sdk_delta']=max(r['exact']['bytes']-r['direct']['bytes'] for r in sdk)
 missing=[]
 for lost in range(16):
  pred=[None if i==lost else d for i,d in enumerate(dec)]
  missing.append([pred.count(None),sum(d!=None and d!=t for d,t in zip(pred,truth))])
 four=dict(hold_wrong_per16=missing)
 if m=='09-03':
  # (durable index, emitted events) at crash. Resume from durable index.
  five=dict(before_after=[(int(d>e),int(d<e)) for d,e in [(0,1),(1,1)]],save_first=[1,0],atomic=[0,0])
 elif m=='10-05':
  def play(events):
   state='open'
   for op in events:state='corrected' if op=='edit' else 'cancelled'
   return state
  five=dict(arrival=[play(e) for e in [('edit','cancel'),('cancel','edit')]],causal=play(['edit','cancel']))
 elif m=='02-01':
  five=dict(mock_cuts=60,later_calls=0,completed_before_cut=sum(sum(r['cuts']) for r in sdk),real_route=None)
 else:five=stop(m)
 fifo=keyed=0
 for i,j in pairs:
  recv=[(j,dec[j]),(i,dec[i])]
  fifo+=sum(x!=y[0] for x,y in zip((i,j),recv))
  by_id={packet[0]:packet for packet in recv}
  keyed+=sum(by_id[x][0]!=x or by_id[x][1]!=dec[x] for x in (i,j))
 assert (fifo,keyed)==(240,0)
 six=dict(total=240,fifo_wrong=fifo,keyed_wrong=keyed)
 times=[(i*2.5)//10 for i in range(16)]
 blocks=defaultdict(set)
 for c,t in zip(C,times):blocks[c].add(t)
 ex=[(i,j) for i,j in pairs if C[i]==C[j] and times[i]!=times[j]]
 seven=dict(split=sum(len(t)>1 for t in blocks.values()),witness=ex[:1],before=stats(C),after=stats(zip(C,times)))
 bench[m]={n:latency(data,n) for n in [1,4]}
 eight=dict(path='bench.json/'+m)
 nine=dict(conflicts=len(conflict),witness=conflict[:1],extra=sum(len(v)-1 for v in groups.values()),labels=max(map(len,groups.values())))
 if m=='02-01':
  real=[(r['exact']['seen'],True) for r in sdk]+[(i+1,v) for r in sdk for i,v in enumerate(r['cuts'])]
  nine['mock_pair_conflicts']=sum(a==b and x!=y for (a,x),(b,y) in combinations(real,2))
 if next(r for r in qs if r['id']=='PW-A'+m+'-10')['case'].startswith('Nym'):
  ten=dict(real_bounds=None,example_mcu=[7,1,2],interval=[.7,.9],needs='complete inventory, route per flow, exceptions and bypass checks')
 else:
  ten=dict(min_classes=len(set(truth)),under=nine['extra'],over=sum(len(v) for v in groups.values())-len(set(truth)),condition='C equal implies T equal on full domain')
 for j,value in enumerate([one,two,three,four,five,six,seven,eight,nine,ten],1):answers[f'PW-A{m}-{j:02}']=value
assert len(answers)==len(qs)==120 and set(answers)=={r['id'] for r in qs}
for n,v in [('bench',bench),('fixtures',fixtures)]:Path(n+'.json').write_text(json.dumps(v,indent=1)+'\n')
with open('answers.tsv','w') as f:
 print('id','scope','result',sep='\t',file=f)
 for k,v in sorted(answers.items()):
  print(k,'conditional' if k.endswith('-10') else 'local' if k.endswith('-08') else 'synthetic',enc(v).decode(),sep='\t',file=f)
print('conflicting scenarios',sum(v['conflicts']>0 for k,v in answers.items() if k.endswith('-09')))
print('median of 12 p95',*[statistics.median(d[w]['p95_ns'] for d in bench.values()) for w in [1,4]])
