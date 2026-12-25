import base64,hashlib,json,pathlib,subprocess,sys,time,resource
from signature_worker import verify,recovered
work=pathlib.Path(sys.argv[1])
N=int(sys.argv[2])
for name in ('ordinary','wide'):
 x=json.loads((work/(name+'.json')).read_text())
 items=[dict(domain=x['domain'],payload=json.loads(base64.b64decode(e['header']))['payload'],now=x['now']) for e in x['envelopes']]
 ref=verify(items,'reference');assert verify(items,'previous')==ref and verify(items,'cached')==ref
 # Tampered values / recovery parity / wrong domain / expired authorization cannot hit cached verification.
 import copy
 for mutate in (lambda a:a['payload'].__setitem__('value',str(int(a['payload']['value'])+1)),lambda a:a['payload'].__setitem__('signature',a['payload']['signature'][:-2]+('1c' if a['payload']['signature'].endswith('1b') else '1b')),lambda a:a['domain'].__setitem__('version','2'),lambda a:a.__setitem__('now',9999)):
  bad=copy.deepcopy(items[0]);mutate(bad)
  try:verify([bad],'cached')
  except ValueError:pass
  else:raise AssertionError('mutation accepted')
 def run(mode,count):
  proc=subprocess.Popen([sys.executable,str(pathlib.Path(__file__).with_name('signature_worker.py'))],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
  h=hashlib.sha256();t=time.perf_counter();done=0
  try:
   while done<count:
    batch=[items[(done+i)%len(items)] for i in range(min(1024,count-done))]
    proc.stdin.write(json.dumps(dict(items=batch,mode=mode),separators=(',',':')).encode()+b'\n');proc.stdin.flush()
    line=proc.stdout.readline();o=json.loads(line)['results'];assert len(o)==len(batch)
    for i,r in enumerate(o):assert r==ref[(done+i)%len(items)]
    h.update(line);done+=len(o)
   peak=int(next(z for z in pathlib.Path('/proc/'+str(proc.pid)+'/status').read_text().splitlines() if z.startswith('VmHWM:')).split()[1])
   elapsed=time.perf_counter()-t
  finally:proc.stdin.close();assert proc.wait()==0
  return dict(mode=mode,profile=name,rows=count,distinct=len(items),seconds=elapsed,worker_peak_kib=peak,sha256=h.hexdigest(),scope='repeat workload; JSON IPC; window and digest rechecked; no network')
 # Same 4096 requests for paired speed. Million repeated verification independently, not unique.
 a=run('previous',4096);b=run('cached',4096);assert a['sha256']==b['sha256'];print(json.dumps(a),flush=True);print(json.dumps(b),flush=True)
 if N:print(json.dumps(run('cached',N)),flush=True)
