"""Local 2 x 2 sensitivity analysis. Run only in a disposable checkout."""
import base64,csv,hashlib,itertools,json,os,subprocess,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
SOURCE=ROOT/'bnb-integration/grants-bg200/grant200/verify78'
if not SOURCE.is_dir():SOURCE=ROOT/'grant200/verify78'
def preflight():
 for f,h in json.loads((HERE/'pins.json').read_text()).items():
  b=(SOURCE/f).read_bytes()
  if hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()!=h:raise ValueError(f)
def main():
 preflight()
 perf=SOURCE/'performance'
 sample=(perf/'sample.mjs').read_text()
 old="limit:String(varied?size*97:size/2),single:varied?'97':'1'"
 assert sample.count(old)==1
 src=sample.replace(old,"limit:String(cap),single:'97'").replace('function fixture(size){',"""function fixture(size){
 let cap=0
 for(let i=0;i<(process.argv[5]==='half'?size/2:size);i++)cap+=varied?1+(i*43)%97:1""")
 methods=['upstream','local','optimized']
 orders=list(itertools.permutations(methods))
 design=[('unit','all'),('varied','half'),('unit','half'),('varied','all')]
 n=100000
 with tempfile.NamedTemporaryFile(mode='w',dir=perf,suffix='.mjs') as script, (HERE/'trials.csv').open('x') as f:
  script.write(src);script.flush()
  w=csv.writer(f,lineterminator='\n')
  w.writerow(['rep','block','amount','accepted','order','method','ms','peak_KiB','position_errors'])
  for rep in range(12):
   for block in range(4):
    i=(rep+block)%4
    a,k=design[i]
    target=n if k=='all' else n//2
    expected=b'\1'*target+b'\0'*(n-target)
    for j,m in enumerate(orders[(rep+i)%6]):
     data=json.loads(subprocess.check_output(['node',script.name,m,str(n),a,k],cwd=perf))
     v=base64.b64decode(data['vector'],validate=True)
     if data['n']!=n or data['method']!=m or v!=expected:raise ValueError((rep,a,k,m))
     w.writerow([rep,block,a,target,j,m,data['ms'],data['peakKiB'],0])
     f.flush()
if __name__=='__main__':main()
