"""Offline research-only EIP-3009 signature verification; never signs or submits a transaction.
Domain metadata must be independently authenticated against deployed token; no on-chain nonce check.
"""
import ctypes,ctypes.util,re
from cryptography.hazmat.primitives.asymmetric import ec,utils
from cryptography.hazmat.primitives import hashes
from cryptography.exceptions import InvalidSignature
P=0xfffffffffffffffffffffffffffffffffffffffffffffffffffffffefffffc2f
N=0xfffffffffffffffffffffffffffffffebaaedce6af48a03bbfd25e8cd0364141
G=(0x79be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798,0x483ada7726a3c4655da4fbfc0e1108a8fd17b448a68554199c47d08ffb10d4b8)
lib=ctypes.CDLL(ctypes.util.find_library('crypto'))
f=lib.EVP_Q_digest
f.argtypes=[ctypes.c_void_p,ctypes.c_char_p,ctypes.c_char_p,ctypes.c_void_p,ctypes.c_size_t,ctypes.c_void_p,ctypes.POINTER(ctypes.c_size_t)];f.restype=ctypes.c_int
def need(ok,msg):
 if not ok:raise ValueError(msg)
def keccak(raw):
 b=ctypes.create_string_buffer(32);n=ctypes.c_size_t()
 need(f(None,b'KECCAK-256',None,raw,len(raw),b,ctypes.byref(n))==1 and n.value==32,'Keccak')
 return b.raw
def word(n):
 need(type(n)==int and 0<=n<2**256,'uint256');return n.to_bytes(32,'big')
def data(v,n):
 need(isinstance(v,str) and re.fullmatch('0x[0-9a-fA-F]{%d}'%(n*2),v) is not None,'hex width');return bytes.fromhex(v[2:])
def aw(v):return bytes(12)+data(v,20)
def qty(v):
 need(isinstance(v,str) and re.fullmatch('0|[1-9][0-9]{0,77}',v) is not None,'amount');return int(v)
DOMAIN=keccak(b'EIP712Domain(string name,string version,uint256 chainId,address verifyingContract)')
TRANSFER=keccak(b'TransferWithAuthorization(address from,address to,uint256 value,uint256 validAfter,uint256 validBefore,bytes32 nonce)')
need(TRANSFER.hex()=='7c7c6cdb67a18743f49ec6fa9b35f50d52ed05cbed4cc592e13b44501c1a2267','EIP-3009 typehash')
need(keccak(b'').hex()=='c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470','Keccak known answer')
def typed_digest(domain,a):
 need(domain['chainId'] in (25,338) and isinstance(domain['name'],str) and isinstance(domain['version'],str),'domain')
 ds=keccak(DOMAIN+keccak(domain['name'].encode())+keccak(domain['version'].encode())+word(domain['chainId'])+aw(domain['verifyingContract']))
 st=keccak(TRANSFER+aw(a['from'])+aw(a['to'])+word(qty(a['value']))+word(a['validAfter'])+word(a['validBefore'])+data(a['nonce'],32))
 return keccak(b'\x19\x01'+ds+st)
def add(a,b):
 if a is None:return b
 if b is None:return a
 x,y=a;u,v=b
 if x==u and (y+v)%P==0:return None
 k=((3*x*x)*pow(2*y,-1,P) if x==u else (v-y)*pow((u-x)%P,-1,P))%P
 z=(k*k-x-u)%P
 return z,(k*(x-z)-y)%P
def mul(n,p):
 out=None
 while n:
  if n&1:out=add(out,p)
  p=add(p,p);n>>=1
 return out
def recover(digest,r,s,v):
 need(0<r<N and 0<s<=N//2 and v in (27,28),'signature range or high-s')
 y=pow((r*r*r+7)%P,(P+1)//4,P)
 need((y*y-r*r*r-7)%P==0,'invalid R')
 if y%2!=v-27:y=P-y
 R=(r,y)
 z=int.from_bytes(digest,'big')%N
 Q=mul(pow(r,-1,N),add(mul(s,R),mul((-z)%N,G)))
 need(Q is not None,'point at infinity')
 pub=ec.EllipticCurvePublicNumbers(*Q,ec.SECP256K1()).public_key()
 # Native cryptography independently checks ECDSA math on the recovered public key.
 try:pub.verify(utils.encode_dss_signature(r,s),digest,ec.ECDSA(utils.Prehashed(hashes.SHA256())))
 except InvalidSignature:raise ValueError('ECDSA invalid')
 return '0x'+keccak(word(Q[0])+word(Q[1]))[-20:].hex()
def verify(domain,a,now):
 need(a['asset'].lower()==domain['verifyingContract'].lower(),'asset')
 need(type(now)==int and type(a['validAfter'])==int and type(a['validBefore'])==int and 0<=a['validAfter']<now<a['validBefore']<2**256 and qty(a['value'])>0,'window or amount')
 sig=data(a['signature'],65)
 d=typed_digest(domain,a)
 signer=recover(d,int.from_bytes(sig[:32],'big'),int.from_bytes(sig[32:64],'big'),sig[64])
 need(signer==a['from'].lower(),'wrong signer')
 return {'signature':'verified_against_supplied_domain','signer':signer,'digest':'0x'+d.hex(),'action':False}
if __name__=='__main__':
 import sys,json
 try:
  raw=sys.stdin.buffer.read(32769);need(len(raw)<=32768,'input too large')
  req=json.loads(raw);print(json.dumps(verify(req['domain'],req['payload'],req['now'])))
 except (ValueError,KeyError,TypeError,OverflowError):
  sys.exit('signature rejected')
