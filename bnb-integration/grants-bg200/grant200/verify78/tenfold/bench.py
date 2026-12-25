from pathlib import Path
from subprocess import check_output
import sys
from pins import verify
verify()
matrix={'binary':['sdk','new'],'steady':['sdk','new'],'objects':['sdk','prior','new'],'json':['sdk','prior','new','bridge']}
def cases():
 for i in range(12):
  for m,l in matrix.items():
   k=i%len(l)
   for kind in (['fixed','varied'] if i%2==0 else ['varied','fixed']):
    for j,method in enumerate(l[k:]+l[:k]):
     yield m,kind,i+1,j+1,method
if __name__=='__main__':
 dest=Path(sys.argv[1]) if len(sys.argv)>1 else Path('measurements.csv')
 seen={}
 with dest.open('x') as out:
  print('mode,kind,pair,order,method,ms,rssKiB,inputBytes,outputBytes,sha256',file=out)
  for mode,kind,i,j,name in cases():
   result=check_output(['node','worker.mjs',mode,name,kind],text=True).strip()
   fields=result.split(',')
   key=mode,kind
   if len(fields)!=5 or seen.setdefault(key,fields[2:])!=fields[2:]:raise RuntimeError((key,i,name,result,seen[key]))
   print(mode,kind,i,j,name,result,sep=',',file=out,flush=True)
   if i==1:print(mode,kind,name,fields[:4],flush=True)
