"""Verify pinned Ethereum proof control, official Whitechain metadata and synthetic OP output.
No RPC, no trusted L1 finality acquisition. Input files are external, never vendored.
"""
import ctypes, ctypes.util, hashlib, importlib.util, json, pathlib, sys, time, statistics, tracemalloc, zlib
from functools import lru_cache
PINS={
 'proof/benchmarks/replay/proof.py':'b28e0310840ffdfbaa4d28b703f58e7680ffce86',
 'proof/benchmarks/replay/helios_fixture/block.json':'0c0cfe7ec2be8e9512d29cf7440c8c62e71970d9',
 'proof/benchmarks/replay/helios_fixture/proof.json':'05aa3652f05573bc132f2ec7ca9fc69a83c9c095',
 'proof/benchmarks/replay/helios_fixture/block_miner_proof.json':'f49a9b83134a2a349293684d3658836588d0032f',
 'bootstrap/mainnet/rollup.json':'4af1af87a644c68bc98a7039d96d15dfef583cbf',
 'bootstrap/mainnet/l1-addresses.json':'76b4d74812e7b42b181e45628978d09d8268cc57',
 'bootstrap/testnet/rollup.json':'6ee49157ef763045a5a62be3ba4d5f3eb334d6ec',
 'bootstrap/testnet/l1-addresses.json':'51f2bf3e7216795942c83128f386a0fd67e0b74f'}
def need(ok,msg):
 if not ok: raise ValueError(msg)
def load(root):
 for p,h in PINS.items():
  b=(root/p).read_bytes();need(hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==h,'blob mismatch '+p)
 # OpenSSL EVP Keccak provider, not NIST SHA3. Pinned upstream module is unmodified.
 lib=ctypes.CDLL(ctypes.util.find_library('crypto'));f=lib.EVP_Q_digest
 f.argtypes=[ctypes.c_void_p,ctypes.c_char_p,ctypes.c_char_p,ctypes.c_void_p,ctypes.c_size_t,ctypes.c_void_p,ctypes.POINTER(ctypes.c_size_t)];f.restype=ctypes.c_int
 def digest(b):
  out=ctypes.create_string_buffer(32);n=ctypes.c_size_t()
  need(f(None,b'KECCAK-256',None,b,len(b),out,ctypes.byref(n))==1 and n.value==32,'Keccak unavailable')
  return out.raw
 need(digest(b'').hex()=='c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470','Keccak selftest')
 need(digest(b'abc').hex()=='4e03657aea45a94fc7d47ba826c8d667c0d1e6e33a64a036ec44f58fa12d6c45','Keccak selftest')
 class Hash:
  def __init__(self,b):self.b=b
  def digest(self):return digest(self.b)
 original=hashlib.new
 hashlib.new=lambda name,b=b'',**kw: Hash(b) if name=='keccak-256' else original(name,b,**kw)
 try:
  spec=importlib.util.spec_from_file_location('pinned_proof',root/'proof/benchmarks/replay/proof.py')
  m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
  # Its digest function calls hashlib.new at runtime; inject equivalent tested provider explicitly.
  m.digest=digest
 finally:hashlib.new=original
 return m

def config(root,net):
 r=json.loads((root/f'bootstrap/{net}/rollup.json').read_text());a=json.loads((root/f'bootstrap/{net}/l1-addresses.json').read_text())
 need((r['l1_chain_id'],r['l2_chain_id'])==((1,1875) if net=='mainnet' else (11155111,1874)),'chain pair')
 need(r['deposit_contract_address']==a['OptimismPortalProxy'] and r['l1_system_config_address']==a['SystemConfigProxy'],'config mismatch')
 need(a['DisputeGameFactoryProxy']!='0x'+'0'*40 and a['AnchorStateRegistryProxy']!='0x'+'0'*40,'missing dispute contracts')
 return {'l1Chain':r['l1_chain_id'],'l2Chain':r['l2_chain_id'],'l1Genesis':r['genesis']['l1'],'l2Genesis':r['genesis']['l2'],'factory':a['DisputeGameFactoryProxy'],'registry':a['AnchorStateRegistryProxy']}
PASSER='0x4200000000000000000000000000000000000016'
def check_output(m,cfg,anchor,block,passer):
 # anchor is a separately authenticated, accepted output supplied by caller; not an RPC claim.
 # No trust establishment here. Only version-0 single-chain output roots supported.
 need(anchor['l1Chain']==cfg['l1Chain'] and anchor['l2Chain']==cfg['l2Chain'] and anchor['factory']==cfg['factory'] and anchor['registry']==cfg['registry'],'anchor scope')
 need(anchor['height']==block['height']>=cfg['l2Genesis']['number'],'height')
 need(passer['address'].lower()==PASSER,'message passer identity')
 state=m.binary(block['stateRoot'],32);storage=m.binary(passer['storageHash'],32);bh=m.binary(block['hash'],32)
 need(m.verify_each(state,[passer])==1,'MPT proof')
 need(not passer['storageProof'],'passer account only')
 expected=m.digest(bytes(32)+state+storage+bh)
 need(expected==m.binary(anchor['outputRoot'],32),'output commitment mismatch')
 return 'matches_supplied_anchor_not_l1_finality'

def synthetic(m,cfg):
 # Construct real hash-linked MPT leaf using synthetic fields, with no assertion of on-chain data.
 st=m.digest(m.rlp(b''));code=m.digest(b'');value=m.rlp([0,1,st,code])
 leaf=m.rlp([b'\x20'+m.digest(m.binary(PASSER,20)),value]);root=m.digest(leaf)
 hx=lambda b:'0x'+b.hex()
 block={'height':cfg['l2Genesis']['number']+1,'stateRoot':hx(root),'hash':hx(m.digest(b'synthetic block'))}
 proof={'address':PASSER,'storageHash':hx(st),'codeHash':hx(code),'nonce':'0x0','balance':'0x1','accountProof':[hx(leaf)],'storageProof':[]}
 anchor={k:cfg[k] for k in ('factory','registry','l1Chain','l2Chain')};anchor.update(height=block['height'],outputRoot=hx(m.digest(bytes(32)+root+st+m.binary(block['hash'],32))))
 need(check_output(m,cfg,anchor,block,proof).startswith('matches'),'control')
 cases=[({**anchor,'l1Chain':999},block,proof),({**anchor,'l2Chain':999},block,proof),({**anchor,'factory':PASSER},block,proof),({**anchor,'height':0},block,proof),({**anchor,'outputRoot':hx(bytes(32))},block,proof),(anchor,{**block,'hash':hx(bytes(32))},proof),(anchor,block,{**proof,'balance':'0x2'}),(anchor,block,{**proof,'storageHash':hx(bytes(32))}),(anchor,block,{**proof,'accountProof':[]})]
 for a,b,p in cases:
  try:check_output(m,cfg,a,b,p)
  except (ValueError,StopIteration,KeyError):continue
  raise AssertionError('mutation accepted')
 return len(cases)
def bench(m,root):
 base=root/'proof/benchmarks/replay/helios_fixture'
 block=json.loads((base/'block.json').read_text());accounts=[json.loads((base/p).read_text()) for p in ('proof.json','block_miner_proof.json')]
 state=m.binary(block['stateRoot'],32);panel=m.panel_of(accounts);expected=m.reference(accounts)
 def plain():
  rows=json.loads(m.canonical(accounts));need(m.verify_each(state,rows)==len(expected),'each')
 def shared():
  rows=json.loads(m.canonical(accounts));nodes={m.digest(b):b for b in m.raw_paths(rows)}
  need(m.walk(state,panel,lambda _,h:nodes[h])[2]==m.reference(rows),'shared')
 # Wire paths both use zlib6. Packet decoder cryptographically checks receiver paths.
 view=m.View({'header':block,'accounts':accounts},list(range(len(accounts))))
 wire0=len(zlib.compress(m.canonical(accounts),6));wire1=len(view.full)
 need(m.decode(view.full,state,panel,{})==expected,'frame')
 def measure(fn):
  vals=[]
  for _ in range(7):
   start=time.perf_counter_ns()
   for __ in range(60):m.unrlp.cache_clear();fn()
   vals.append((time.perf_counter_ns()-start)/60/1e6)
  m.unrlp.cache_clear();tracemalloc.start();fn();peak=tracemalloc.get_traced_memory()[1];tracemalloc.stop()
  return {'median_ms':statistics.median(vals),'samples_ms':vals,'python_traced_peak_bytes':peak}
 return {'source':'archived Ethereum Helios control, not Whitechain','height':int(block['number'],16),'proof_paths':len(expected),'zlib6_json_bytes':wire0,'packet_bytes':wire1,'individual':measure(plain),'shared':measure(shared),'note':'timing JSON parse + proof check; packet wire comparison separate; Python traced allocation not RSS'}
if __name__=='__main__':
 root=pathlib.Path(sys.argv[1]);m=load(root);cfgs={n:config(root,n) for n in ('mainnet','testnet')}
 print(json.dumps({'official_config':cfgs,'synthetic_negative_cases':sum(synthetic(m,c) for c in cfgs.values()),'ethereum_control_benchmark':bench(m,root),'whitechain_actual_proof':'not obtained','l1_finality':'not verified'},indent=2))
