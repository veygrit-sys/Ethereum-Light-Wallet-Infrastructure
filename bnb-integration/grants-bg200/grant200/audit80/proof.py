"""Offline OR proof of membership of a committed pair in a small inference table.
Research only. Variable time. No chain or authority."""
import ctypes as ct, secrets, hashlib, time, json
s=ct.CDLL('libsodium.so.23')
assert s.sodium_init()>=0
s.sodium_version_string.restype=ct.c_char_p
q=2**252+27742317777372353535851937790883648493
def enc(x):return (x%q).to_bytes(32,'little')
def op(fn,*xs):
 b=ct.create_string_buffer(32)
 if getattr(s,'crypto_'+fn)(b,*xs)!=0:raise ValueError()
 return b.raw
def add(a,b):return op('core_ristretto255_add',a,b)
def mul(k,p):return op('scalarmult_ristretto255',enc(k),p) if k%q else bytes(32)
def point(tag):return op('core_ristretto255_from_hash',hashlib.sha512(b'bg200-v1/'+tag).digest())
G,H,J=map(point,[b'x',b'y',b'blind'])
def pair(x,y):return add(mul(x,G),mul(y,H))
def table(n):return [pair(i,(3*i+2)//4) for i in range(n)]
def rand():return secrets.randbelow(q)
def relation(C,t,c,z):return add(mul(z,J),mul(-c,op('core_ristretto255_sub',C,t)))
def challenge(C,T,R,ctx):
 return int.from_bytes(hashlib.sha512(b'bg200-or-v1'+enc(len(T))+C+b''.join(T+R)+ctx).digest(),'little')%q
def prove(C,T,i,r,ctx):
 c=[rand() for _ in T];z=[rand() for _ in T]
 c[i]=0
 R=[relation(C,t,a,b) for t,a,b in zip(T,c,z)]
 c[i]=(challenge(C,T,R,ctx)-sum(c))%q
 z[i]=(z[i]+c[i]*r)%q
 return b''.join(map(enc,c+z))
def verify(C,T,P,ctx):
 if not T or len(P)!=64*len(T) or len(C)!=32 or s.crypto_core_ristretto255_is_valid_point(C)!=1:return False
 v=[int.from_bytes(P[i:i+32],'little') for i in range(0,len(P),32)]
 if max(v)>=q:return False
 c=v[:len(T)]
 R=[relation(C,t,a,b) for t,a,b in zip(T,c,v[len(T):])]
 return sum(c)%q==challenge(C,T,R,ctx)
if __name__=='__main__':
 for n in (4,16,256):
  T=table(n);i=n-1;r=rand();C=add(T[i],mul(r,J));ctx=b'56/invoice-1/v1'
  start=time.perf_counter_ns();P=prove(C,T,i,r,ctx);mid=time.perf_counter_ns()
  assert verify(C,T,P,ctx)
  end=time.perf_counter_ns()
  bad=add(C,H)
  assert not verify(bad,T,prove(bad,T,i,r,ctx),ctx)
  assert not verify(C,T,P,ctx+b'x') and not verify(C,T,P[:-1],ctx)
  assert not verify(C,T,bytes([P[0]^1])+P[1:],ctx)
  print(json.dumps(dict(sodium=s.sodium_version_string().decode(),n=n,bytes=len(P),prove_us=(mid-start)/1000,verify_us=(end-mid)/1000,rejected=4)))
