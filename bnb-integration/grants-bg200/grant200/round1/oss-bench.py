import hashlib,json,sys,time,resource,sqlite3,subprocess,statistics
from pathlib import Path
import numpy as np
def hash_rows(x):
 return hashlib.sha256(json.dumps(x,separators=(',',':')).encode()).hexdigest()
def child(work,mode,n):
 if work=='model':
  inputs=[i%256 for i in range(n)]
  t=time.perf_counter()
  if mode=='python': out=[(3*x+2)//4 for x in inputs]
  else:out=((np.asarray(inputs,dtype=np.int64)*3+2)//4).tolist()
  runtime=time.perf_counter()-t
  assert out==[divmod(3*x+2,4)[0] for x in inputs]
 else:
  rows=[(i%1000,i,i%7) for i in range(n)]
  t=time.perf_counter()
  if mode=='sqlite':
   db=sqlite3.connect(':memory:')
   db.execute('CREATE TABLE data(key INTEGER,known INTEGER,value INTEGER)')
   db.executemany('INSERT INTO data VALUES(?,?,?)',rows)
   got=db.execute('SELECT key,known,value FROM (SELECT *,row_number() OVER (PARTITION BY key ORDER BY known DESC) AS rn FROM data) WHERE rn=1 ORDER BY key').fetchall()
   out=[list(x) for x in got]
  else:
   seen={}
   for key,known,value in rows:
    if key not in seen or seen[key][0]<known:seen[key]=(known,value)
   out=[[k,*seen[k]] for k in sorted(seen)]
  runtime=time.perf_counter()-t
  required=[[k,n-1-((n-1-k)%1000),(n-1-((n-1-k)%1000))%7] for k in range(min(n,1000))]
  assert out==required
 print(json.dumps(dict(work=work,mode=mode,n=n,ms=round(runtime*1000,4),out_sha256=hash_rows(out),max_rss_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,python=sys.version.split()[0],numpy=np.__version__,sqlite=sqlite3.sqlite_version)))
if len(sys.argv)==4:
 child(sys.argv[1],sys.argv[2],int(sys.argv[3]))
else:
 for work,modes,ns in [('model',['python','numpy'],[10000,1000000]),('history',['python','sqlite'],[10000,100000])]:
  for n in ns:
   trial=[]
   for m in [*modes,*reversed(modes),*modes]:
    row=json.loads(subprocess.check_output([sys.executable,__file__,work,m,str(n)],text=True));trial.append(row);print(json.dumps(row),flush=True)
   assert len({r['out_sha256'] for r in trial})==1
