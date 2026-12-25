"""Real archived Ethereum proof replay. Not Whitechain or independently authenticated L1 finality."""
import gzip, hashlib, json, pathlib, resource, statistics, sys, time
from functools import lru_cache
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'phase2'))
from proof_replay import load,need
PINS={'26074000':'2759a22a2d8f52eee9af36f3181bb7a1b304ad81','26146000':'a21e8b0f803f66e316f72526a23c15c7ed1d8ab7','26218000':'00b4282325748eb862681edcb1e98c5184ff121d'}
def records(path):
 # Incremental top-level JSON-array parsing, at most one record and a 64 KiB look-ahead.
 with gzip.open(path,'rt',encoding='utf-8') as f:
  dec=json.JSONDecoder();buf='';eof=False
  def fill():
   nonlocal buf,eof
   part=f.read(65536);buf+=part;eof=not part
  def ws():
   nonlocal buf
   while True:
    buf=buf.lstrip()
    if buf or eof:return
    fill()
  ws();need(buf.startswith('['),'array');buf=buf[1:];ws()
  if buf.startswith(']'):buf=buf[1:];ws();need(not buf and eof,'trailing');return
  while True:
   while True:
    try:v,end=dec.raw_decode(buf);break
    except json.JSONDecodeError:
     if eof:raise
     need(len(buf)<4*1024*1024,'record too large');fill()
   buf=buf[end:];yield v;ws()
   if buf.startswith(']'):
    buf=buf[1:];ws();need(not buf and eof,'trailing');return
   need(buf.startswith(','),'separator');buf=buf[1:];ws()
def main():
 root=pathlib.Path(sys.argv[1]);sources=pathlib.Path(sys.argv[2]);mode=sys.argv[3]
 need(mode in ('baseline','memo','materialized'),'mode')
 m=load(root);base=m.digest
 files=[]
 for n,h in PINS.items():
  p=sources/(n+'.json.gz');data=p.read_bytes();need(hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()==h,'archive hash');files.append(p)
 del data
 def run():
  out=hashlib.sha256();checks=0;blocks=[];hits=misses=0
  for p in files:
   rows=json.load(gzip.open(p,'rt')) if mode=='materialized' else records(p)
   for row in rows:
    m.unrlp.cache_clear()
    m.digest=lru_cache(maxsize=4096)(base) if mode=='memo' else base
    height=m.check_header(row);root_hash=m.binary(row['header']['stateRoot'],32);accounts=row['accounts']
    checks+=m.verify_each(root_hash,accounts)
    vals=m.reference(accounts)
    out.update(m.canonical([height,row['header']['hash'],[v.hex() for v in vals]]));blocks.append(height)
    if mode=='memo':
     c=m.digest.cache_info();hits+=c.hits;misses+=c.misses;m.digest.cache_clear()
    m.digest=base
  return dict(checks=checks,heights=blocks,digest=out.hexdigest(),hash_hits=hits,hash_misses=misses)
 samples=[];last=None
 for _ in range(5):
  t=time.perf_counter();r=run();samples.append(time.perf_counter()-t)
  need(last is None or last==r,'nonrepeatable');last=r
 print(json.dumps(dict(mode=mode,samples_s=samples,median_s=statistics.median(samples),peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,**last)))
if __name__=='__main__':main()
