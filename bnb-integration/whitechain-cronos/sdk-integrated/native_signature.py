"""Native OpenSSL EC recovery, with existing EIP712 serialization and independent ECDSA check.
Only public-data verification. Caller must independently authenticate token domain and on-chain state."""
import ctypes as C,sys,pathlib,json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'phase3'))
import eip3009 as ref
from cryptography.hazmat.primitives.asymmetric import ec,utils
from cryptography.hazmat.primitives import hashes
from cryptography.exceptions import InvalidSignature
L=ref.lib;V=C.c_void_p;I=C.c_int;Z=C.c_size_t
def fn(n,args,out):
 f=getattr(L,n);f.argtypes=args;f.restype=out;return f
nid=fn('OBJ_txt2nid',[C.c_char_p],I)(b'secp256k1')
group_new=fn('EC_GROUP_new_by_curve_name',[I],V);group_free=fn('EC_GROUP_free',[V],None)
ctx_new=fn('BN_CTX_new',[],V);ctx_free=fn('BN_CTX_free',[V],None)
point_new=fn('EC_POINT_new',[V],V);point_free=fn('EC_POINT_free',[V],None)
bn_new=fn('BN_bin2bn',[V,I,V],V);bn_free=fn('BN_free',[V],None)
compressed=fn('EC_POINT_set_compressed_coordinates',[V,V,V,I,V],I)
mul=fn('EC_POINT_mul',[V,V,V,V,V,V],I)
octets=fn('EC_POINT_point2oct',[V,V,I,V,Z,V],Z)
def native_recover(digest,r,s,v):
 ref.need(0<r<ref.N and 0<s<=ref.N//2 and v in (27,28),'signature range or high-s')
 g=group_new(nid);ctx=ctx_new();pts=[];bns=[]
 try:
  ref.need(g and ctx,'EC context')
  def bn(n):
   x=bn_new(ref.word(n),32,None);ref.need(x,'BN');bns.append(x);return x
  def pt():
   x=point_new(g);ref.need(x,'point');pts.append(x);return x
  R,Q=pt(),pt()
  ref.need(compressed(g,R,bn(r),v-27,ctx)==1,'invalid R')
  inv=pow(r,-1,ref.N);z=int.from_bytes(digest,'big')%ref.N
  # Q = (-z/r)G + (s/r)R; coefficients reduced modulo group order.
  ref.need(mul(g,Q,bn((-z*inv)%ref.N),R,bn((s*inv)%ref.N),ctx)==1,'recover')
  out=C.create_string_buffer(65);ref.need(octets(g,Q,4,out,65,ctx)==65,'point at infinity')
  raw=out.raw;pub=ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256K1(),raw)
  try:pub.verify(utils.encode_dss_signature(r,s),digest,ec.ECDSA(utils.Prehashed(hashes.SHA256())))
  except InvalidSignature:raise ValueError('ECDSA invalid')
  return '0x'+ref.keccak(raw[1:])[-20:].hex()
 finally:
  for x in bns:bn_free(x)
  for x in pts:point_free(x)
  if ctx:ctx_free(ctx)
  if g:group_free(g)
def batch(items,mode):
 ref.need(mode in ('reference','native') and isinstance(items,list) and 0<len(items)<=1024,'batch')
 old=ref.recover
 if mode=='native':ref.recover=native_recover
 try:return [ref.verify(a['domain'],a['payload'],a['now']) for a in items]
 finally:ref.recover=old
if __name__=='__main__':
 try:
  raw=sys.stdin.buffer.read(8*1024*1024+1);ref.need(len(raw)<=8*1024*1024,'input limit')
  items=json.loads(raw);out=batch(items,sys.argv[1]);peak=int(next(x for x in pathlib.Path("/proc/self/status").read_text().splitlines() if x.startswith("VmHWM:")).split()[1]);print(json.dumps({"results":out,"vmhwm_kib":peak},separators=(',',':')))
 except (ValueError,TypeError,KeyError,OverflowError):sys.exit('signature verification rejected')
