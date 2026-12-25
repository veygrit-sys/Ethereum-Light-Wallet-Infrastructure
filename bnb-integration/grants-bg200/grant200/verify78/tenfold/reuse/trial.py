"""Offer both implementations equivalent caller-owned BPR1 output capacity."""
from pathlib import Path
import csv,os,sys,subprocess,tempfile
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parents[1]
os.chdir(root)
sys.path.insert(0,str(root))
from bench import cases,verify
from report import summarize

config={m:['sdk','new'] for m in ('binary','steady')}
def order():
 for row in cases():
  if row[0] in config:yield row

def source():
 code=Path('worker.mjs').read_text()
 for old,new in [
  ("const [mode,method,kind]","const {allocate,prepare,packedInto}=await import('./reuse/slab.mjs')\nconst [mode,method,kind]"),
  ("if(binary)return {p,bytes:encode(p,rows)}","if(binary){const bytes=encode(p,rows);return {p,bytes,slab:allocate(n,bytes.length).fill(0xa5)}}"),
  ("return packed(p,bytes,0)","return packedInto(p,bytes,0,input.slab)"),
  ("{out,balances}=response(b)","{out,balances}=prepare(b,input.slab)"),
  ("const rss=process.resourceUsage().maxRSS","const rss=process.resourceUsage().maxRSS\nassert.equal(out,batch.slab)")]:
  if code.count(old)!=1:raise RuntimeError(old)
  code=code.replace(old,new)
 return code

def references():
 expected={}
 for r in csv.DictReader(Path('measurements.csv').open()):
  k=r['mode'],r['kind']
  if k[0] not in config:continue
  v=(int(r['inputBytes']),int(r['outputBytes']),r['sha256'])
  if expected.setdefault(k,v)!=v:raise RuntimeError(k)
 if len(expected)!=4:raise RuntimeError('incomplete reference')
 return expected

def run(path,refs):
 with tempfile.NamedTemporaryFile(dir='.',suffix='.mjs',mode='w') as worker,path.open('x') as out:
  worker.write(source());worker.flush()
  print('mode,kind,pair,order,method,ms,rssKiB,inputBytes,outputBytes,sha256',file=out)
  for mode,kind,i,j,m in order():
   s=subprocess.check_output(['node',worker.name,mode,m,kind],text=True).strip()
   f=s.split(',')
   if len(f)!=5 or (int(f[2]),int(f[3]),f[4])!=refs[mode,kind]:raise RuntimeError(s)
   print(mode,kind,i,j,m,s,sep=',',file=out,flush=True)

if __name__=='__main__':
 verify()
 refs=references()
 path=Path('reuse')/(sys.argv[2] if len(sys.argv)>2 else 'samples.csv')
 if '--run' in sys.argv:run(path,refs)
 summarize(path,order(),config,refs)
