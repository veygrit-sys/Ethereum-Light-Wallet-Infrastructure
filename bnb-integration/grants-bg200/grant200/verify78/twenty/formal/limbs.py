"""Relate the unsigned update in Wide::spend to the base-10^16 digit model."""
import ctypes as c, subprocess,random,hashlib,pathlib,tempfile
if not __debug__:raise RuntimeError('enable assertions')
z3path = pathlib.Path('/lib/x86_64-linux-gnu/libz3.so.4')
assert hashlib.sha256(z3path.read_bytes()).hexdigest()=='7accc397d4ac387468b09489bdaff9d82bfac4ca6a7e339b8fbb2167edf9c1c0'
z=c.CDLL(str(z3path))
def fun(name,result,*types):
    f=getattr(z,'Z3_'+name)
    f.argtypes=types
    f.restype=result
    return f
ptr=c.c_void_p
string=c.c_char_p
cfg=fun('mk_config',ptr)()
ctx=fun('mk_context',ptr,ptr)(cfg)
run=fun('eval_smtlib2_string',string,ptr,string)
print('Z3',fun('get_full_version',string)().decode())
base=10**16
query=f'''(set-logic QF_LIA)
(declare-const a Int)(declare-const v Int)(declare-const c Int)
(define-fun B () Int {base})
(define-fun M () Int {2**64})
(assert (and (<= 0 a) (< a B) (<= 0 v) (< v B) (<= 0 c) (<= c 1)))
(define-fun cost () Int (mod (+ v c) M))
(define-fun borrow () Int (ite (< a cost) 1 0))
(define-fun digit () Int (mod (+ (mod (- a cost) M) (* B borrow)) M))
(assert (or (not (= cost (+ v c))) (< digit 0) (>= digit B)
 (not (= (+ a (* B borrow)) (+ v c digit)))))
(check-sat)'''
assert run(ctx,query.encode()).strip()==b'unsat'
print('unsigned 64-bit digit update / base 10^16 counterexample UNSAT')
top=2**256-1
edge=sorted({0,1,top-1,top}|{10**i+j for i in range(1,78) for j in [-1,0,1]})
pairs=[(a,b) for a in edge for b in edge]
rng=random.Random(70121)
pairs.extend((rng.getrandbits(256),rng.getrandbits(256)) for _ in range(16384))
with tempfile.TemporaryDirectory() as d:
 path=d+'/limbs'
 subprocess.run(['g++','-std=c++17','-O3','-Wall','-Wextra','-Werror','limbs.cpp','-o',path],check=True)
 got=subprocess.check_output([path],input=''.join(f'{a} {b}\n' for a,b in pairs),text=True)
 for (a,b),s in zip(pairs,got.splitlines(),strict=True):
  assert s==f'{int(a>=b)} {a-b if a>=b else a}'
 print('uint256 parser, subtraction and decimal output pairs',len(pairs),'accepted',sum(a>=b for a,b in pairs),'mismatch 0')
