"""Additional matched full JSON trial with a specialized native writer."""
import csv,sys,os,subprocess,tempfile
from pathlib import Path
from bench import verify
from report import summarize,hashes
verify()
names=['sdk','new','control','fast']
repeat='--repeat' in sys.argv
path='native-repeat-measurements.csv' if repeat else 'native-measurements.csv'
def order():
 for i in range(12):
  k=(i+2*repeat)%4
  for kind in (['fixed','varied'] if (i+repeat)%2==0 else ['varied','fixed']):
   for j,m in enumerate(names[k:]+names[:k]):yield 'native',kind,i+1,j+1,m
def run():
 if not os.environ.get('TENFOLD_BUILD'):raise RuntimeError('export TENFOLD_BUILD')
 code=Path('worker.mjs').read_text()
 for old,new in [
    ("...(json?['bridge']:[])","...(json?['control','fast']:[])"),
    ('function run(input){',"""const {fastJson,controlJson}=await import('./native/index.mjs')
function run(input){
 if(method==='fast')return fastJson(input)
 if(method==='control')return controlJson(input,SessionBudgetTracker)""")]:
  assert code.count(old)==1
  code=code.replace(old,new)
 with tempfile.NamedTemporaryFile(dir='.',suffix='.mjs',mode='w') as f:
  f.write(code);f.flush()
  with Path(path).open('x') as out:
   print('mode,kind,pair,order,method,ms,rssKiB,inputBytes,outputBytes,sha256',file=out)
   seen={}
   for mode,kind,i,j,m in order():
    s=subprocess.check_output(['node',f.name,'json',m,kind],text=True).strip()
    fields=s.split(',')
    assert len(fields)==5 and seen.setdefault(kind,fields[2:])==fields[2:]
    print(mode,kind,i,j,m,s,sep=',',file=out,flush=True)
    if i==1:print(kind,m,s[:28],file=sys.stderr)
if __name__=='__main__':
 if '--run' in sys.argv:run()
 refs={('native',k):digest for (m,k),digest in hashes() if m=='json'}
 summarize(path,order(),{'native':names},refs)
