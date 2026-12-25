"""Separate processes per phase. No disk witness or network."""
import json,os,sys,time,resource,statistics,subprocess,hashlib
from pathlib import Path
if not __debug__:raise RuntimeError('enable assertions')
if len(sys.argv)==1:
 def child(stage,inp):
  return json.loads(subprocess.check_output([sys.executable,'-B',__file__,stage],input=json.dumps(inp).encode()))
 records=[]
 for x in [0,1,2,3,127,128,254,255]:
  plain=child('plain',x)
  assert plain.pop('output')==[0,1,2,2][x%4]+3*(x//4)
  gen=child('prove',x)
  verify=child('verify',gen.pop('packet'))
  records.append({'x':x,'plain':plain,'prove':gen,'verify':verify})
 summary={stage:{'median_us':statistics.median(r[stage]['us'] for r in records),'peak_KiB':max(r[stage]['peak_KiB'] for r in records)} for stage in ['plain','prove','verify']}
 json.dump(dict(summary=summary,records=records),open('costs.json','w'),indent=2)
 print(summary)
 sys.exit(0)
root=Path('../../audit80')
if not root.exists():root=Path('../../round3')
b=(root/'proof.py').read_bytes()
assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()=='e9876c2a3acb6b77ba4529e486a300a9465b1cc6'
sys.path.insert(0,str(root))
import proof as f
assert f.s.sodium_version_string()==b'1.0.18'
stage=sys.argv[1];inp=json.load(sys.stdin);out={};ctx=b'BG200/test/56'
if stage!='plain': T=f.table(256)
if stage=='prove':
 r=f.rand();C=f.add(T[inp],f.mul(r,f.J))
if stage=='verify':C,P=map(bytes.fromhex,inp)
clock=time.perf_counter_ns
if stage=='plain':
 t=clock()
 for _ in range(10000):v=(3*inp+2)//4
 us=(clock()-t)/1e7
 out.update(output=v)
elif stage=='prove':
 t=clock();P=f.prove(C,T,inp,r,ctx);us=(clock()-t)/1000
 out.update(packet=[C.hex(),P.hex()],proofBytes=len(P))
else:
 t=clock();ok=f.verify(C,T,P,ctx);us=(clock()-t)/1000
 assert ok and not f.verify(C,T,P,ctx+b'changed')
print(json.dumps(dict(out,us=us,peak_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)))
