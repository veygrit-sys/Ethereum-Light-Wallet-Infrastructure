"""Bounded model conservation, limb borrows, malformed inputs and native output parity."""
import hashlib,itertools,json,pathlib,random,subprocess,sys,tempfile
work=pathlib.Path(sys.argv[1]);count=0
for budget in range(9):
 for rows in itertools.product(range(9),repeat=4):
  left=budget;spent=0
  for n in rows:
   if n<=left:left-=n;spent+=n
   assert left>=0 and spent+left==budget
  count+=1
M=(1<<256)-1;rng=random.Random(3009)
cases=[(0,[0,1,M]),(M,[M,1,0]),(1<<64,[1,(1<<64)-1,1]),(1<<192,[1,(1<<192)-1,1])]
for _ in range(128):
 b=rng.getrandbits(256);cases.append((b,[rng.getrandbits(256) for _ in range(64)]))
engines=[p for p in (work/'kernel-cpp',work/'kernel-rust') if p.is_file()]
with tempfile.TemporaryDirectory() as loc:
 p=pathlib.Path(loc);f=p/'input';o=p/'out'
 for left,rows in cases:
  f.write_bytes(b''.join(a.to_bytes(32,'little') for a in rows));l=left;flags=[]
  for a in rows:
   ok=a<=l
   if ok:l-=a
   flags.append(ok)
  for e in engines:
   subprocess.run([str(e.resolve()),'wide',format(left,'x'),str(f),str(o)],check=True,stdout=subprocess.DEVNULL)
   assert o.read_bytes()==bytes(flags)
 f.write_bytes(b'\0'*31)
 for e in engines:
  assert subprocess.run([str(e.resolve()),'wide','1',str(f),str(o)],stdout=subprocess.DEVNULL).returncode!=0
print(json.dumps({'bounded_sequences':count,'wide_cases':len(cases),'wide_rows':sum(len(x[1]) for x in cases),'native_executed':[e.name for e in engines],'formal_lean':'not compiled here'}))
