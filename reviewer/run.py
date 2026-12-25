"""Offline comparison. The two SDK source files must already exist locally."""
import sys,hashlib,json,subprocess,platform,statistics,time
from pathlib import Path
D=Path(__file__).resolve().parent
root=D.parent
pin=json.loads((D/'pins.json').read_text())
def check(p,h):
 b=p.read_bytes()
 if hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()!=h:raise ValueError('Source changed: '+str(p))
for f,h in pin['objects'].items():check(root/f,h)
mod,core,opt,compact,review,worker,table,cache=[root/f for f in pin['objects']]
def trial(sdk):
 import os
 for f,h in [('budget.ts','3854d0e7b717812cc5fbc95970fd7aeb53d229c0'),('errors.ts','0eaf98e250f8e1f001596f7a737d1270de4fcc01')]:check(sdk/f,h)
 raw=[]
 node=subprocess.check_output(['node','-v'],text=True).strip()
 for timing in ['core','io']:
  for amount in ['unit','varied']:
   methods=['sdk','sdk-detailed','new'] if timing=='core' else ['sdk-detailed','new']
   for i in range(12 if timing=='core' else 4):
    j=i%len(methods)
    for m in methods[j:]+methods[:j]:
     r=json.loads(subprocess.check_output(['node',worker.name,m,amount,'decimal','all',timing],cwd=worker.parent,env=dict(os.environ,BNB_BUDGET_SOURCE=str(sdk))))
     if r['accepted']!=100000 or r['mismatches'] or r['rows']!=100000:raise ValueError(r)
     raw.append(dict(r,pair=i))
   for m in methods:
    group=[x for x in raw if (x['method'],x['amountKind'],x['includeIO'])==(m,amount,timing)]
    values=[r['ms'] for r in group]
    print(timing,amount,m,len(values),round(statistics.median(values),3),round(max(values),3),max(r['peakKiB'] for r in group),flush=True)
 print(json.dumps(dict(node=node,os=platform.system(),arch=platform.machine(),source=pin,raw=raw),separators=(',',':')))
if __name__=='__main__':
 if len(sys.argv)==2:trial(Path(sys.argv[1]).resolve())
 else:
  subprocess.run(['node',str(D/'test.mjs')],check=True)
  subprocess.run(['node',str(D/'matrix.mjs')],check=True,stdout=subprocess.DEVNULL)
  print('70 fault cases passed')
