import csv, hashlib, platform, sys, subprocess as sp
from pathlib import Path
from statistics import median
root=Path(__file__).resolve().parent
methods=['review','release','encode','borrow','copy','atAll','materialize','append']
def version():
 return hashlib.sha256((root.parent/'sdk.mjs').read_bytes()).hexdigest()
sdk=version()
sp.run([sys.executable,str(root.parent/'pins.py')],check=True)
records={}
dest=Path(sys.argv[1]) if len(sys.argv)>1 else root/'samples.csv'
with dest.open('x') as stream:
 csvout=csv.writer(stream,lineterminator='\n')
 csvout.writerow('trial kind method ms peakKiB poolBytes checkpointBytes frameBytes'.split())
 for i in range(8):
  for name in methods[i:]+methods[:i]:
   for kind in (['fixed','varied'] if i%2==0 else ['varied','fixed']):
    v=sp.check_output(['node',str(root/'sample.mjs'),kind,name],text=True).strip().split(',')
    if len(v)!=5 or version()!=sdk:raise RuntimeError((kind,name,v))
    csvout.writerow([i+1,kind,name,*v]);stream.flush()
    records.setdefault((name,kind),[]).append(tuple(map(float,v)))
print('Node',sp.check_output(['node','--version'],text=True).strip(),platform.system(),platform.machine(),'SDK SHA256',sdk)
for method in methods:
 for kind in ['fixed','varied']:
  v=records[method,kind]
  print(method,kind,'median_ms %.6f median_process_peak_KiB %g max_process_peak_KiB %g'%(median(x[0] for x in v),median(x[1] for x in v),max(x[1] for x in v)))
