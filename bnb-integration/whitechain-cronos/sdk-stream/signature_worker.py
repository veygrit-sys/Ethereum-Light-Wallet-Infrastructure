"""Persistent local verifier. Cache only successful cryptographic recovery, not policy or settlement.
All request windows, digest serialization, signer equality, and policy checks remain per request."""
import functools,sys,pathlib,json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'sdk-integrated'))
import native_signature as native
ref=native.ref
@functools.lru_cache(maxsize=1024)
def recovered(d,r,s,v):
 return native.native_recover(d,r,s,v)
@functools.lru_cache(maxsize=128)
def separator(name,version,chain,contract):
 return ref.keccak(ref.DOMAIN+ref.keccak(name.encode())+ref.keccak(version.encode())+ref.word(chain)+ref.aw(contract))
def digest(domain,a):
 ref.need(domain['chainId'] in (25,338) and isinstance(domain['name'],str) and isinstance(domain['version'],str),'domain')
 ds=separator(domain['name'],domain['version'],domain['chainId'],domain['verifyingContract'])
 st=ref.keccak(ref.TRANSFER+ref.aw(a['from'])+ref.aw(a['to'])+ref.word(ref.qty(a['value']))+ref.word(a['validAfter'])+ref.word(a['validBefore'])+ref.data(a['nonce'],32))
 return ref.keccak(b'\x19\x01'+ds+st)
def verify(items,mode):
 ref.need(isinstance(items,list) and 0<len(items)<=1024,'batch')
 old=ref.recover;old_d=ref.typed_digest
 try:
  ref.recover={'previous':native.native_recover,'cached':recovered,'reference':old}[mode]
  if mode=='cached':ref.typed_digest=digest
  return [ref.verify(a['domain'],a['payload'],a['now']) for a in items]
 finally:ref.recover=old;ref.typed_digest=old_d
if __name__=='__main__':
 for line in iter(lambda:sys.stdin.buffer.readline(8*1024*1024+1),b''):
  if len(line)>8*1024*1024 or not line.endswith(b'\n'):sys.exit('invalid frame')
  try:
   req=json.loads(line);out=verify(req['items'],req['mode'])
   print(json.dumps({'results':out},separators=(',',':')),flush=True)
  except (ValueError,KeyError,TypeError,OverflowError):print('{"error":"signature rejected"}',flush=True)
