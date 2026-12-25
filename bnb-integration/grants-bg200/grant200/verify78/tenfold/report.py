"""Audit all order positions, vectors, serialized response hashes, and summarize."""
from pathlib import Path
from statistics import median
import math,csv,sys
from bench import cases,matrix

def summarize(raw,expected,config,hashes):
 if not __debug__:raise RuntimeError('assertions required')
 rows=list(csv.DictReader(Path(raw).open()))
 for r,(mode,kind,i,j,m) in zip(rows,expected,strict=True):
  assert [r[k] for k in ['mode','kind','pair','order','method']]==[mode,kind,str(i),str(j),m]
  assert int(r['rssKiB'])>0 and 0<float(r['ms'])<math.inf
  assert (int(r['inputBytes']),int(r['outputBytes']),r['sha256'])==hashes[mode,kind]
 writer=csv.writer(sys.stdout,lineterminator='\n')
 writer.writerow(['mode','kind','method','n','median_ms','p95_ms','maxRSS_KiB','speed_vs_sdk','wins','wins10x'])
 for mode,names in config.items():
  for kind in ['fixed','varied']:
   for m in names:
    group=[r for r in rows if r['mode']==mode and r['kind']==kind and r['method']==m]
    t=[float(r['ms']) for r in group]
    assert len(t)==12 and all(sum(int(r['order'])==k for r in group)==12//len(names) for k in range(1,len(names)+1))
    if m=='sdk':ref=t
    med=median(t)
    writer.writerow([mode,kind,m,len(t),f'{med:.6f}',f'{max(t):.6f}',max(int(r['rssKiB']) for r in group),
         f'{median(ref)/med:.5f}',sum(a<b for a,b in zip(t,ref)),sum(10*a<=b for a,b in zip(t,ref))])

def hashes():
 import json,struct,hashlib
 def encode(x):return json.dumps(x,separators=(',',':')).encode()
 def digest(inp,out):return len(inp),len(out),hashlib.sha256(out).hexdigest()
 n=100000
 for kind in ['fixed','varied']:
  asset='0x'+'1'*40
  units=[1 if kind=='fixed' else 1+(43*i)%97 for i in range(n)]
  total=left=sum(units)
  p=dict(chain=56,asset=asset,agent='a',version='v1',**{'from':0},until=100,revoked=False,limit=str(total),single='97',recipients=['m'])
  balances=bytearray()
  inputs=bytearray(b'{"p":'+encode(p)+b',"rows":[')
  start=len(inputs)
  outputs=bytearray(b'{"results":[')
  for i,u in enumerate(units):
   if i:inputs+=b',';outputs+=b','
   left-=u
   inputs+=encode(dict(chain=56,asset=asset,agent='a',version='v1',recipient='m',id=str(i),units=str(u)))
   outputs+=encode(dict(state='within_declared_budget',remaining=str(left),action=False))
   balances+=struct.pack('<d',left)
  inputs+=b']}'
  outputs+=b'],"reserved":['+inputs[start:]
  yield ('json',kind),digest(inputs,outputs)
  yield ('objects',kind),digest(b'',bytes([1])*n)
  meta=encode([56,asset,'a','v1','m',str(total),'97',0,100,False])
  buf=b'BPE1'+struct.pack('<II',n,len(meta))+meta+bytes(-len(meta)%4)+struct.pack('<%dI'%n,*range(n))+struct.pack('<%dI'%n,*units)
  response=b'BPR1'+struct.pack('<I',n)+balances+bytes(n)+buf
  for mode in ['binary','steady']:yield (mode,kind),digest(buf,response)
if __name__=='__main__':summarize('measurements.csv',cases(),matrix,dict(hashes()))
