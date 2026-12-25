"""Independent arbitrary-precision oracle for the externally measured file pairs."""
from pathlib import Path
from collections import Counter
import json,hashlib,sys
profiles=['base','sparse','wide','mixed','combined']
kinds=['fixed','varied']
token='0x'+'1'*40
def pack(x):return json.dumps(x,separators=(',',':'),ensure_ascii=False).encode()
def digest(b):return hashlib.sha256(b).hexdigest()
def fixture(f,k,n=100000):
 assert f in profiles and k in kinds
 wide=f in ('wide','combined')
 multi=f in ('sparse','mixed','combined')
 mix=f in ('mixed','combined')
 scale=(1<<231)+11 if wide else 1
 m=['m','retail','api','data','cloud','ops','x7','x8'] if multi else ['m']
 amt=lambda j:scale*(1 if k=='fixed' else 1+43*j%97)
 cap=sum(amt(j) for j in range(n))
 if mix:cap=cap*71//100
 assert cap<2**256
 base=dict(chain=56,asset=token,agent='a',version='v1')
 p={**base,'from':0,'until':100,'revoked':False,'limit':str(cap),'single':str(97*scale),'recipients':m}
 rows=[]
 for i in range(n):
  j=i-1 if mix and i%10==3 else i
  key='inv-'+str(11*((j*7919)%100000)+101) if multi else str(j)
  recipient='other' if mix and i%10==6 else m[i%len(m)]
  rows.append(dict(**base,recipient=recipient,id=key,units=str(amt(i))))
 return p,rows
def oracle(p,rows):
 counts=Counter()
 accepted={}
 results=[]
 spent=0
 for i,r in enumerate(rows):
  reason=None
  if r['id'] in accepted:reason='replay'
  elif any(r[key]!=p[key] for key in ('chain','asset','agent','version')):reason='scope_or_expiry'
  else:
   s=r['units']
   try:u=int(s)
   except (ValueError,TypeError):u=-1
   if not(0<=u<2**256 and str(u)==s and 1<=len(r['id'])<=256 and r['recipient'] in p['recipients']):reason='policy'
   elif u==0 or u>int(p['single']) or spent+u>int(p['limit']):reason='budget'
   else:
    accepted[r['id']]=r
    spent+=u
    results.append(dict(state='within_declared_budget',remaining=str(int(p['limit'])-spent),action=False))
  if reason:results.append(dict(state='hold',reason=reason,action=False))
  counts[reason or 'accept']+=1
 return dict(results=results,reserved=list(accepted.values())),counts
def generate(root):
 manifest={}
 for f in profiles:
  for k in kinds:
   key=f+'-'+k
   p,rows=fixture(f,k)
   inputs=pack(dict(p=p,rows=rows))
   expected,counts=oracle(p,rows)
   out=pack(expected)
   (root/key).write_bytes(inputs)
   manifest[key]=dict(n=len(rows),counts=dict(counts),bytesIn=len(inputs),bytesOut=len(out),inputSHA=digest(inputs),responseSHA=digest(out))
   del inputs,out,rows,expected
 return manifest
if __name__=='__main__':
 result=generate(Path(sys.argv[1]))
 print(json.dumps(result,indent=2))
