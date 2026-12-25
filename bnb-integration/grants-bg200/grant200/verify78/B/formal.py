import ctypes as c,hashlib,subprocess,tempfile,pathlib,os
def check(p,h):assert hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()==h
check('/lib/x86_64-linux-gnu/libz3.so.4','7accc397d4ac387468b09489bdaff9d82bfac4ca6a7e339b8fbb2167edf9c1c0')
lean=pathlib.Path(os.environ['LEAN']);check(lean,'3e0d0d3d801675359f2d4cf9815bfdb417b20b92fdd9d48b3b14c95bbae28bbf')
sat=lean.with_name('cadical')
check(sat,'48bbd538966156dedba887201e656549152a9eaf6ac5a72e00d47f26fcf3c846')
print('Cadical SHA256',hashlib.sha256(sat.read_bytes()).hexdigest())
# Exact Boolean certificate of incompatibility of candidate and a failed gate.
with tempfile.TemporaryDirectory() as d:
 path=pathlib.Path(d)/'hold.cnf'
 path.write_text('p cnf 4 5\n-4 1 0\n-4 2 0\n-4 3 0\n4 0\n-1 -2 -3 0\n')
 r=subprocess.run([str(sat),'-q',str(path)],capture_output=True)
 assert r.returncode==20 and b'UNSATISFIABLE' in r.stdout
 print('candidate and failed metadata gate UNSAT')
z=c.CDLL('libz3.so.4')
def fun(n,ret,*args):
 f=getattr(z,'Z3_'+n);f.argtypes=args;f.restype=ret;return f
p=c.c_void_p;s=c.c_char_p
cfg=fun('mk_config',p)();ctx=fun('mk_context',p,p)(cfg)
run=fun('eval_smtlib2_string',s,p,s)
print(fun('get_full_version',s)())
assert run(ctx,b'(declare-const x Int)(declare-const y Int)(declare-const t Int)(declare-const u Int)(assert (and (>= x 0) (>= y 0) (>= t 0) (>= u 0)))')==b''
for term in ['(= (= (div (+ (* 3 x) 2) 4) y) (and (<= (* 4 y) (+ (* 3 x) 2)) (< (+ (* 3 x) 2) (* 4 (+ y 1)))))','(= (<= (+ x y) t) (and (<= x t) (<= y (- t x))))','(= (and (<= x t) (< t u)) (and (< x u) (<= x t) (< (- t x) (- u x))))']:
 out=run(ctx,('(push)(assert (not '+term+'))(check-sat)(pop)').encode())
 print(term,out);assert out.strip()==b'unsat'
