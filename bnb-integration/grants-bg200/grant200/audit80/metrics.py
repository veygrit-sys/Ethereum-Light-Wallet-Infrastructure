import resource,sys,json,time,os
def rss():return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
if sys.argv[1]=='tee':
 print('local devices', [x for x in ['/dev/sgx_enclave','/dev/sgx/enclave','/dev/tdx_guest','/dev/sev-guest','/dev/attestation/quote'] if os.path.exists(x)])
 for n in (1,10000):
  t=time.perf_counter_ns()
  for _ in range(n):out=[(3*x+2)//4 for x in range(256)]
  print('plain batch ns',(time.perf_counter_ns()-t)/n)
elif sys.argv[1]=='proof':
 from proof import *
 T=table(256);r=rand();C=add(T[3],mul(r,J))
 print('setup KiB',rss())
 P=prove(C,T,3,r,b'demo');print('after prove KiB',rss())
 assert verify(C,T,P,b'demo');print('after verify KiB',rss())
else:
 rows=[str(i if sys.argv[1]=='distinct' else i%10) for i in range(100000)]
 plain=json.dumps(rows)
 keys=list(dict.fromkeys(rows));lookup={k:i for i,k in enumerate(keys)}
 packed=json.dumps([keys,[lookup[r] for r in rows]])
 d,v=json.loads(packed);assert [d[i] for i in v]==json.loads(plain)
 print(sys.argv[1],len(plain),len(packed),rss(),'KiB')
