"""Independent parity/signer check against prior recovery for distinct digests, no cache.
The fixed synthetic test private key is not used for any chain or production funds."""
import pathlib,sys,time,json,hashlib,resource,subprocess,statistics,os
parent=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(parent/'sdk-integrated'))
import native_signature as native
ref=native.ref
file=pathlib.Path(sys.argv[1]);binary=sys.argv[2];N=file.stat().st_size//97
assert N==1000000 and file.stat().st_size==97*N
rset=set();zset=set()
with file.open('rb') as f:
 for i in range(N):
  b=f.read(97);assert len(b)==97 and b[:32]==hashlib.sha256(i.to_bytes(8,'little')).digest()
  rset.add(b[32:64]);zset.add(b[:32])
assert len(rset)==len(zset)==N
del rset,zset
d=0x87654321;q=ref.mul(d,ref.G);signer='0x'+ref.keccak(ref.word(q[0])+ref.word(q[1]))[-20:].hex()
def unpack(b):return (b[:32],int.from_bytes(b[32:64],'big'),int.from_bytes(b[64:96],'big'),b[96])
with file.open('rb') as f:
 for i in range(0,N,7919):
  f.seek(i*97);assert ref.recover(*unpack(f.read(97)))==signer
 f.seek(0);data=f.read(256*97)
small=file.with_name('compare256.bin');small.write_bytes(data);vectors=[unpack(data[i:i+97]) for i in range(0,len(data),97)]
samples={}
for mode,fn in [('python_reference',ref.recover),('prior_native',native.native_recover)]:
 s=[]
 for _ in range(3):
  t=time.perf_counter()
  for v in vectors:assert fn(*v)==signer
  s.append(time.perf_counter()-t)
 samples[mode]=s
samples['cpp_known_public_key']=[]
for _ in range(3):
 t=time.perf_counter();p=subprocess.run([binary,'verify','256','1',str(small)],check=True,capture_output=True,text=True);assert json.loads(p.stdout)['rows']==256
 samples['cpp_known_public_key'].append(time.perf_counter()-t)
print(json.dumps({'unique_digests':N,'unique_r':N,'reference_stratified':len(range(0,N,7919)),'paired_rows':256,'samples_s':samples,'median_s':{k:statistics.median(v) for k,v in samples.items()},'scope':'synthetic digest kernel only. C++ known public key and parity check, Python recovers address. One thread. Comparison not identical API or full x402. Unique check separate, not timed.'},indent=2))
