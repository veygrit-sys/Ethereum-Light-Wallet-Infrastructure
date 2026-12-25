"""Offline prevalidated limited-width lanes. Python integers are the independent oracle."""
import ctypes as ct,sys,random,json,subprocess,statistics,resource,time,os,shutil
from pathlib import Path
assert __debug__ and sys.byteorder=='little'
root=Path(sys.argv[1])
MAX=2**32-1
TOP=2**64-1
N=100000
R=31

def cases():
 rng=random.Random(6351)
 for length in [0,1,2,3,4,5,7,8,9,15,16,17,31,32,33,127,129,255]:
  for j in range(72):
   ids=sorted(rng.sample(range(MAX+1),length))
   fixed=rng.choice([1,97,MAX,2**31]) if j%2==1 else 0
   amounts=[fixed or rng.choice([MAX,1,2,2**31,rng.randrange(1,MAX+1)]) for _ in ids]
   mode=(j//2)%6
   if mode==1 and length:amounts[rng.randrange(length)]=0
   if mode==2 and length>=2:
    i=rng.randrange(1,length);ids[i]=ids[i-1]
   if mode==3 and length:
    i=rng.randrange(length);amounts[i]=MAX if amounts[i]!=MAX else 1
   if mode==4 and length>=2:ids.reverse()
   cap=rng.choice([TOP,0,1,MAX,sum(amounts),max(sum(amounts)-1,0),sum(amounts)//2])
   yield ids,amounts,cap,97 if mode==5 else MAX,fixed
 yield [1,2,3],[60,41,40],100,100,0
 yield list(range(20)),[MAX]*20,TOP,MAX,MAX
 yield list(range(17)),[MAX]*17,TOP,MAX,0
 yield [0,1,MAX],[2,1,1],1,2,0
 yield list(range(24)),[1]*24,11,1,1

def oracle(ids,amounts,cap,single,fixed):
 if fixed>single or ids!=sorted(set(ids)) or any(not (0<x<=single) or (fixed and fixed!=x) for x in amounts):return None
 rows=[]
 for a in amounts:
  ok=int(cap>=a)
  cap-=ok*a
  rows.append([str(cap),ok])
 return rows

U,Q,B=ct.c_uint32,ct.c_uint64,ct.c_uint8
def load(name):
 fn=ct.CDLL(str(root/(name+'.so'))).review
 fn.argtypes=[ct.POINTER(U),ct.POINTER(U),U,Q,U,U,ct.POINTER(Q),ct.POINTER(B)]
 fn.restype=ct.c_int
 return fn

def check(name):
 fn=load(name);counts=[0,0]
 for ids,amounts,cap,single,fixed in cases():
  expect=oracle(ids,amounts,cap,single,fixed)
  n=len(ids);words=U*n
  rem=(Q*n)(*[9]*n);verdict=(B*n)(*[2]*n)
  result=fn(words(*ids),words(*amounts),n,cap,single,fixed,rem,verdict)
  assert result==int(expect is not None)
  counts[result]+=1
  if result:assert [[str(r),o] for r,o in zip(rem,verdict)]==expect
  else:assert all(x==9 for x in rem) and all(x==2 for x in verdict)
 return counts

def bench(name,kind,copy):
 fn=load(name)
 ids=(U*N)();amounts=(U*N)();cap=0
 for i in range(N):
  ids[i]=i
  amounts[i]=1 if kind=='fixed' else 1+i*43%97
  cap+=amounts[i]
 fixed=int(kind=='fixed')
 left=(Q*N)();ok=(B*N)()
 src,target=(ids,amounts),(left,ok)
 if copy:
  src=((U*N)(),(U*N)());target=((Q*N)(),(B*N)())
 times=[]
 for j in range(R+5):
  t=time.perf_counter_ns()
  if copy:
   ct.memmove(src[0],ids,4*N);ct.memmove(src[1],amounts,4*N)
  code=fn(src[0],src[1],N,cap,97,fixed,target[0],target[1])
  if copy:
   ct.memmove(left,target[0],8*N);ct.memmove(ok,target[1],N)
  elapsed=time.perf_counter_ns()-t
  assert code==1 and left[N-1]==0 and ok[N-1]==1
  if j>=5:times.append(elapsed)
 for i in range(N):
  cap-=amounts[i];assert left[i]==cap and ok[i]==1
 return [times,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss]

if len(sys.argv)>2:
 print(json.dumps(bench(sys.argv[2],sys.argv[3],sys.argv[4]=='copy')))
 sys.exit()
names=['scalar','avx2','rust','wasm']
suite=[[ids,a,str(c),s,f,oracle(ids,a,c,s,f)] for ids,a,c,s,f in cases()]
(root/'cases.json').write_text(json.dumps(suite))
record={'n':N,'repeats':R,'warmups':5,'platform':os.uname().machine,'python':sys.version.split()[0],'checks':{},'bench':[]}
record['sdk_projection']=json.loads(subprocess.check_output(['node','against-sdk.mjs',str(root)]))
for key,cmd in [('g++',['g++','--version']),('clang',[os.environ['LLVM_BIN']+'/clang','--version']),('node',['node','--version']),('rustc',['rustc','--version'])]:
 record[key]=subprocess.check_output(cmd,text=True).splitlines()[0] if shutil.which(cmd[0]) else 'unavailable'
for name in names:
 if name=='wasm':status=json.loads(subprocess.check_output(['node','wasm.mjs',str(root),'check']))
 elif (root/(name+'.so')).exists():status=check(name)
 else:continue
 assert status==[sum(x[5] is None for x in suite),sum(x[5] is not None for x in suite)]
 record['checks'][name]={'rejected':status[0],'valid':status[1]}
for kind in ['fixed','varying']:
 for mode in ['resident','copy']:
  for name in record['checks']:
   cmd=['node','wasm.mjs',str(root),kind,mode] if name=='wasm' else [sys.executable,'-B',__file__,str(root),name,kind,mode]
   times,rss=json.loads(subprocess.check_output(cmd))
   assert len(times)==R and min(times)>0
   record['bench'].append(dict(impl=name,amount=kind,io=mode,median_ms=statistics.median(times)/1e6,p95_ms=sorted(times)[29]/1e6,peakRSS_KiB=rss,samples_ns=times))
print(record['checks'])
for row in record['bench']:print(row['impl'],row['amount'],row['io'],row['median_ms'],row['p95_ms'],row['peakRSS_KiB'])
(root/'report.json').write_text(json.dumps(record,separators=(',',':'))+'\n')
shutil.copyfile(root/'report.json','report.json')
