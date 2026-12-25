"""Recompute every table from pinned logs. Standard library, Python >=3.10."""
from measure import HERE,SOURCE,preflight
import hashlib,collections,json,statistics,csv,itertools,math
import subprocess,sys
if not __debug__:raise SystemExit('run with assertions enabled')
methods=['upstream','local','optimized']
FOLLOW=SOURCE/'tenfold'
FILES=SOURCE/'twenty'
PROFILES=('base','sparse','wide','mixed','combined')
AMOUNTS=('fixed','varied')

def file_trials(memory=False,accelerated=False):
 """Check the source pins, every observation and the published round summaries offline."""
 profiles=PROFILES
 if accelerated:
  directory=FILES/'accelerated' if memory else FILES/'accelerated'/'files'
  command=[sys.executable,'-B',str(directory/'compare.py')]
  profiles=('sparse','mixed','combined')
 else:
  directory=FILES/'memory' if memory else FILES
  command=[sys.executable,'-B','bench.py']+(['--memory'] if memory else [])
 actual=subprocess.check_output(command,cwd=FILES)
 assert actual==(directory/'results.csv').read_bytes()
 with (directory/'results.csv').open() as f:
  trials=list(csv.DictReader(f))
 index={(r['profile'],r['kind'],int(r['round'])):r for r in trials}
 assert len(trials)==4*len(profiles) and set(index)==set(itertools.product(profiles,AMOUNTS,(1,2)))
 # These values are called out in prose. A new run needs a fresh interpretation.
 if accelerated and not memory:
  assert all(int(row['memory']) for row in trials)
 elif not memory:
  assert [int(index['base',k,r]['wins20']) for k in AMOUNTS for r in (1,2)]==[11,10,10,12]
 elif not accelerated:
  assert all(round(float(index['mixed','fixed',r]['saved_pct']),1)==49.1 for r in (1,2))
 else:
  assert [int(index['combined','varied',r]['wins20']) for r in (1,2)]==[9,10]
  assert all(int(row['memory']) for row in trials)
 manifest=json.loads((FILES/'manifest.json').read_text())
 assert set(manifest)=={f+'-'+k for f in PROFILES for k in AMOUNTS}
 for f,k in itertools.product(PROFILES,AMOUNTS):
  case=manifest[f+'-'+k]
  assert len(bytes.fromhex(case['inputSHA']))==len(bytes.fromhex(case['responseSHA']))==32
  assert case['n']==100000 and sum(case['counts'].values())==100000
  if f in ('mixed','combined'):
   assert case['counts']==manifest['mixed-'+k]['counts']
   assert set(case['counts'])=={'accept','replay','policy','budget'}
  else:
   assert case['counts']=={'accept':100000}
 return index,manifest

def ledger_evidence():
 """Verify counts in the recorded tests without invoking compilers or a solver."""
 folder=FILES/'formal'
 for src,domain,sequence in [
   ('axioms.txt','BudgetReview','insertMember eligible sameReason stepBound sameStep fullHistory appendRun resume replayPriority heldState noDuplicates boundedStep'),
   ('borrow-axioms.txt','LimbReview','carryBound digitBound digitConservation valueBound resultShape conservation exactDifference'),
   ('../accelerated/formal/axioms.txt','SuffixIndex','decimalUnique rawExact layout addressBound noAlias maskTest byteBound exactInsert historyBound fullMembership wireMembership')]:
  axioms=(folder/src).read_text().splitlines()
  names=sequence.split()
  assert len(axioms)==len(names)
  for name,line in zip(names,axioms):
   prefix=f"'{domain}.{name}' depends on axioms: ["
   assert line.startswith(prefix) and line.endswith(']')
   assert set(line[len(prefix):-1].split(', ')) <= {'propext','Quot.sound','Classical.choice'}
 pre=(folder/'precheck.txt').read_text()
 assert 'ordered batches 44325 splits 173895 ' in pre
 assert 'two-limb subtraction with incoming borrow 151266' in pre
 cross=json.loads((folder/'cross.txt').read_text())
 assert cross['batches']==cross['cpp']==494 and cross['mismatches']==0
 assert sum(cross['acceptReplayScopePolicyBudget'])==cross['positions']==3489
 assert all(v>0 for v in cross['acceptReplayScopePolicyBudget'])
 cpp=json.loads((FILES/'native/tests.json').read_text())
 assert (cpp['batches'],cpp['rows'],cpp['unsupported'])==(49,27710,27)
 rust=json.loads((FILES/'rust/smoke.json').read_text())
 assert rust['rust_measured'] is False and rust['n']==100000 and len(rust['checks'])==4
 assert all(v['accepted']+v['held']==100000 for v in rust['checks'])
 return cross

def evidence():
 """Check archived theorem logs and recompute numeric medians. Does not invoke Lean."""
 qa=json.loads((FOLLOW/'qa.json').read_text())
 assert (qa['batches'],qa['positions'],qa['mismatches'])==(198,233146,0)
 assert (qa['binaryBatches'],qa['binaryPositions'])==(99,226871)
 assert sum(qa['outcome'].values())==qa['positions'] and min(qa['outcome'].values())>0
 formal=FOLLOW/'formal'
 names=['refineScan','allFit','uniformScan','fixedHistory','fixedThreshold',
        'appendReplay','blockHistory','prefixBound','afterHold']
 axioms=(formal/'axioms.txt').read_text().splitlines()
 assert len(axioms)==len(names)
 for name,row in zip(names,axioms):
  prefix=f"'BatchBudget.{name}' depends on axioms: ["
  assert row.startswith(prefix) and row.endswith(']')
  assert set(row[len(prefix):-1].split(', ')) <= {'propext','Quot.sound','Classical.choice'}
 assert (formal/'cross.txt').read_text().strip().endswith('5632 batches, 16142 positions')
 bridge=json.loads((formal/'bridge.txt').read_text().splitlines()[-1])
 assert (bridge['batches'],bridge['calls'],bridge['guarded'],bridge['mismatch'])==(5632,8402,7740,0)
 assert (bridge['nativeBatches'],bridge['packetBatches'])==(453,5626)
 tests=(formal/'precheck.txt').read_text().splitlines()
 assert any('batches 171864 split comparisons 988284 ' in row for row in tests)
 assert any('cap=5 single=10 [7,4,1] => hold, accept, accept' in row for row in tests)
 assert sum(row.startswith('counterexample ') and row.endswith(' UNSAT') for row in tests)==6
 data=json.loads((FOLLOW/'kernels/report.json').read_text())
 assert (data['n'],data['warmups'],data['repeats'])==(100000,5,31)
 assert data['sdk_projection']=={'checked':458,'positions':14827}
 impls=['scalar','avx2','wasm']
 assert all(data['checks'][m]=={'valid':458,'rejected':843} for m in impls)
 table={}
 for row in data['bench']:
  k=row['impl'],row['io'],row['amount']
  ns=sorted(row['samples_ns'])
  assert len(ns)==31 and ns[0]>0 and k not in table
  assert (ns[15]/1e6,ns[29]/1e6)==(row['median_ms'],row['p95_ms'])
  table[k]=ns[15]/1e6
 assert set(table)==set(itertools.product(impls,['resident','copy'],['fixed','varying']))
 return table

def paired(prefix,matrix,offset,outputs,samples='measurements.csv',results='results.csv'):
 """Recompute pair counts and medians from timed samples at matched interfaces."""
 with (FOLLOW/(prefix+samples)).open() as f:
  rows=list(csv.DictReader(f))
 assert len(rows)==24*sum(map(len,matrix.values()))
 table={}
 report=[]
 for mode,order in matrix.items():
  for kind in ['fixed','varied']:
   sub=[r for r in rows if (r['mode'],r['kind'])==(mode,kind)]
   assert len(sub)==12*len(order)
   sig={(int(r['inputBytes']),int(r['outputBytes']),r['sha256']) for r in sub}
   assert len(sig)==1
   inp,out,digest=sig.pop()
   assert outputs.setdefault((mode,kind),(inp,out,digest))==(inp,out,digest)
   assert len(bytes.fromhex(digest))==32 and out>0
   if mode=='objects':
    assert (inp,out,digest)==(0,100000,hashlib.sha256(bytes([1])*100000).hexdigest())
   if mode in ('binary','steady'):
    assert out==inp+900008
    assert outputs['binary',kind]==outputs[mode,kind]
   if mode=='native':
    assert outputs['json',kind]==outputs[mode,kind]
   for i in range(12):
    run=sorted((r for r in sub if int(r['pair'])==i+1),key=lambda r:int(r['order']))
    j=(i+offset)%len(order)
    assert [r['method'] for r in run]==order[j:]+order[:j]
    assert [int(r['order']) for r in run]==list(range(1,len(order)+1))
   times={}
   for method in order:
    test=sorted((r for r in sub if r['method']==method),key=lambda r:int(r['pair']))
    ms=times[method]=[float(r['ms']) for r in test]
    assert all(math.isfinite(t) and t>0 for t in ms)
    rss=max(int(r['rssKiB']) for r in test)
    assert rss>0
    wins=sum(t<ref for t,ref in zip(ms,times['sdk']))
    med=statistics.median(ms)
    table[mode,kind,method]=(med,max(ms),rss,wins)
    ref=statistics.median(times['sdk'])
    ten=sum(10*t<=base for t,base in zip(ms,times['sdk']))
    report.append([mode,kind,method,'12',f'{med:.6f}',f'{max(ms):.6f}',str(rss),
                   f'{ref/med:.5f}',str(wins),str(ten)])
 with (FOLLOW/(prefix+results)).open() as f:
  reader=csv.reader(f)
  assert next(reader)=='mode kind method n median_ms p95_ms maxRSS_KiB speed_vs_sdk wins wins10x'.split()
  assert list(reader)==report
 return table

def followup():
 outputs={}
 matrix={'binary':['sdk','new'],'steady':['sdk','new'],
         'objects':['sdk','prior','new'],'json':['sdk','prior','new','bridge']}
 table=paired('',matrix,0,outputs)
 assert [f"{table['binary',k,'sdk'][0]/table['binary',k,'new'][0]:.2f}"
         for k in ['fixed','varied']]==['9.14','7.63']
 assert table['json','varied','bridge'][0]>table['json','varied','sdk'][0]
 assert all(table[m,k,'sdk'][0]<10*row[0] for (m,k,t),row in table.items())
 native={'native':['sdk','new','control','fast']}
 runs=[paired('native-',native,0,outputs),paired('native-repeat-',native,2,outputs)]
 assert all(r['native',k,'sdk'][0]>10*r['native',k,'fast'][0] for r in runs for k in ('fixed','varied'))
 bins={m:['sdk','new'] for m in ['binary','steady']}
 reuse=[paired('reuse/',bins,0,outputs,'samples.csv'),
        paired('packed-native/',bins,0,outputs,'samples.csv'),
        paired('packed-native/',bins,1,outputs,'repeat.csv','repeat-results.csv')]
 for i,data in enumerate(reuse):
  for mode in bins:
   for kind in ('fixed','varied'):
    assert (data[mode,kind,'sdk'][0]>=10*data[mode,kind,'new'][0])==(i>0)
 return table,runs,reuse

def components():
 """Each operation is measured separately. Results are not additive."""
 with (FOLLOW/'secondary/samples.csv').open() as f:
  rows=list(csv.DictReader(f))
 assert len(rows)==128
 table={}
 for method in ['review','release','encode','borrow','copy','atAll','materialize','append']:
  for kind in ['fixed','varied']:
   test=[r for r in rows if (r['method'],r['kind'])==(method,kind)]
   assert sorted(int(r['trial']) for r in test)==list(range(1,9))
   ms=[float(r['ms']) for r in test]
   assert all(math.isfinite(t) and t>0 for t in ms)
   table[method,kind]=statistics.median(ms),max(ms),max(int(r['peakKiB']) for r in test)
   expected=12504 if kind=='varied' and method!='encode' else 0
   assert all(int(r['checkpointBytes'])==expected for r in test)
 return table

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
def pipeline_trials():
 import importlib.util
 d=FILES/'pipeline'
 spec=importlib.util.spec_from_file_location('pipeline_evidence',d/'analyze.py')
 module=importlib.util.module_from_spec(spec)
 spec.loader.exec_module(module)
 assert subprocess.check_output([sys.executable,'-B',str(d/'analyze.py')])==(d/'audit.csv').read_bytes()
 a=module.load()
 b=module.load(True)
 keys=module.keys
 workload=[(k,r) for k in keys for r in (1,2)]
 def count(metric,other):
  return sum(float(a[k,r,'review'][metric])<float(a[k,r,other][metric]) for k,r in workload)
 assert [count(m,'previous') for m in ('ms','mad','p95')]==[18,15,12]
 assert count('ms','serial')==20
 assert sum(all(a[k,r,'review']['stable']=='1' for r in (1,2)) for k in keys)==4
 assert all(float(a[k,r,'review']['sdk_ratio'])>20 and int(a[k,r,'review']['half']) for k,r in workload)
 return a,b,module.load(2),module.verified()


def steady_trials():
 d=FILES/'pipeline/steady'
 assert subprocess.check_output([sys.executable,'-B',str(d/'audit.py')])==(d/'audit.csv').read_bytes()
 gates=list(csv.DictReader((d/'audit.csv').open()))
 assert len(gates)==138
 data={}
 for tag,folder in [('A',d),('B',d/'pace'),('C',d/'opaque'),('D',d/'overlap'),('E',d/'confirm')]:
  for rec in csv.DictReader((folder/'results.csv').open()):
   data[tag,rec['case'],int(rec['round']),rec['method']]=rec
 assert len(data)==368
 assert subprocess.check_output([sys.executable,'-B',str(d/'confirm/panel.py')])==(d/'confirm/panel.csv').read_bytes()
 for rec in gates:
  if (rec['study'],rec['method'])==('A','steady'):
   assert [rec[x] for x in ['median20','stable20','rss90']]==['1','0','1']
 assert all(len((d/path/'axioms.txt').read_text().splitlines())==n for path,n in [('formal',20),('shape',19),('key',9),('pace/formal',9),('overlap/formal',8)])
 assert json.loads((d/'rust/host.json').read_text())['rust_measured']==False
 assert json.loads((d/'formal/cross.json').read_text())['mismatches']==0
 return data,gates

if __name__=='__main__':
 import io,sys
 s=io.StringIO();out=csv.writer(s,lineterminator='\n')
 out.writerow(['series','amount','N','accepted']+[k+'_'+m for k in ['median_ms','p95_ms','peak_KiB'] for m in methods]+['faster_pairs'])
 out.writerows(check())
 if sys.argv[1:]==['--print']:print(s.getvalue(),end='')
 else:
  assert (HERE/'summary.csv').read_text()==s.getvalue()
  evidence()
  followup()
  components()
  file_trials()
  file_trials(memory=True)
  file_trials(memory=True,accelerated=True)
  file_trials(accelerated=True)
  ledger_evidence()
  pipeline_trials()
  steady_trials()
  print("OK: 4416 additional full responses across five experiments, 65 new theorem records")
  print('OK: 1872 file observations and 39 added theorem records')
  print('OK: 144 prior + 144 crossed observations, 8 table rows, 78 scoped criteria')
  print('OK: 264 follow-up, 192 native JSON, 288 buffer reuse and 128 component observations, numeric samples, archived QA and theorem logs')
  print('OK: 480 file + 480 in-memory + 576 suffix-index observations, 64 round summaries, mixed ledger checks and theorem logs')
