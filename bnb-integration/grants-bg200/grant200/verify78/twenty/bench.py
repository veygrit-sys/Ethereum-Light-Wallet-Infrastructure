"""Independent processes. Save every complete observation. No timing selection."""
from pathlib import Path
import csv,hashlib,json,os,platform,subprocess,sys,time,tempfile
from pins import verify
from fixtures import kinds,profiles
from statistics import median
import math
def orders():
 grid=[(p,k) for p in profiles for k in kinds]
 for r in [1,2]:
  for j in range(12):
   current=grid[j%len(grid):]+grid[:j%len(grid)]
   if r==2:current=current[::-1]
   for f,k in current:
    order=['sdk','cpp']
    if (r+j+profiles.index(f)+kinds.index(k))%2==0:order.reverse()
    for idx,m in enumerate(order):yield r,f,k,j+1,idx+1,m
def digest(f):
 with f.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def run(root,exe,raw,ram=False):
 data=json.loads(Path('manifest.json').read_text())
 for key,v in data.items():assert digest(root/key)==v['inputSHA']
 signature=digest(exe)
 with tempfile.TemporaryDirectory(dir=root) as d,raw.open('x') as log:
  w=csv.writer(log,lineterminator='\n')
  w.writerow('round profile kind pair order method ms peakKiB wall_ms bytesOut sha256'.split())
  for r,f,k,j,i,m in orders():
   key=f+'-'+k
   src=root/key;dst=Path(d)/'out'
   params=(['node','adapter.mjs'] if m=='sdk' else [str(exe)])+[str(src),str(dst)]
   if ram:params=['node','adapter.mjs',str(src),str(dst),'ram-'+m]
   begin=time.perf_counter_ns()
   row=subprocess.check_output(params,text=True).strip().split(',')
   wall=(time.perf_counter_ns()-begin)/1e6
   assert len(row)==2 and 0<float(row[0])<=wall and int(row[1])>0
   n=dst.stat().st_size
   h=digest(dst)
   assert n==data[key]['bytesOut'] and h==data[key]['responseSHA'],(key,j,i,h)
   dst.unlink()
   w.writerow([r,f,k,j,i,m,*row,f'{wall:.6f}',n,h])
   log.flush()
   if i==2 and (f,k)==('base','fixed'):print('round',r,'pair',j,file=sys.stderr,flush=True)
  assert digest(exe)==signature
  for key,v in data.items():assert digest(root/key)==v['inputSHA']

def report(raw):
 data=json.loads(Path('manifest.json').read_text())
 rows=list(csv.DictReader(raw.open()))
 for a,planned in zip(rows,orders(),strict=True):
  assert [a[x] for x in 'round profile kind pair order method'.split()]==list(map(str,planned))
  assert 0<float(a['ms'])<=float(a['wall_ms'])<math.inf and int(a['peakKiB'])>0
  expected=data[a['profile']+'-'+a['kind']]
  assert a['sha256']==expected['responseSHA'] and int(a['bytesOut'])==expected['bytesOut']
 w=csv.writer(sys.stdout,lineterminator='\n')
 w.writerow('round profile kind sdk_ms cpp_ms sdk_p95 cpp_p95 sdk_KiB cpp_KiB speed wins20 saved_pct sdk_wall cpp_wall stable memory'.split())
 for r in ('1','2'):
  for f in profiles:
   for k in kinds:
    sub=[a for a in rows if [a['round'],a['profile'],a['kind']]==[r,f,k]]
    def vector(m,col):return [float(a[col]) for a in sub if a['method']==m]
    A,B=[vector(m,'ms') for m in ('sdk','cpp')]
    x,y=[int(max(vector(m,'peakKiB'))) for m in ('sdk','cpp')]
    wall=[median(vector(m,'wall_ms')) for m in ('sdk','cpp')]
    assert len(A)==len(B)==12
    wins=sum(a>=20*b for a,b in zip(A,B))
    speed=median(A)/median(B)
    values=[median(A),median(B),max(A),max(B),x,y,speed,wins,100*(x-y)/x,*wall,int(speed>=20 and wins>=11),int(y*2<=x)]
    w.writerow([r,f,k,*[f'{z:.6f}' if type(z)==float else z for z in values]])
if __name__=='__main__':
 if not __debug__:raise SystemExit('assertions required')
 verify()
 ram='--memory' in sys.argv
 if ram:sys.argv.remove('--memory')
 raw=Path('memory' if ram else '.')/'observations.csv'
 if len(sys.argv)>1:
  if len(sys.argv)!=4 or sys.argv[1]!='--run':raise SystemExit('--run FIXTURES CXX_BINARY')
  run(Path(sys.argv[2]),Path(sys.argv[3]).resolve(),raw,ram)
 report(raw)
