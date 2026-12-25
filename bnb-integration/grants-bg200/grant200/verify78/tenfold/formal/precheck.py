"""Independent small ledgers, propositional guard, arithmetic preflight."""
import ctypes as c
import hashlib
import itertools
import os
import pathlib
import subprocess
import tempfile

if not __debug__:
    raise RuntimeError("assertions required")
lean = pathlib.Path(os.environ['LEAN'])
cadical = lean.with_name('cadical')
z3path = pathlib.Path('/lib/x86_64-linux-gnu/libz3.so.4')
for file,digest in [
 (lean,'3e0d0d3d801675359f2d4cf9815bfdb417b20b92fdd9d48b3b14c95bbae28bbf'),
 (cadical,'48bbd538966156dedba887201e656549152a9eaf6ac5a72e00d47f26fcf3c846'),
 (z3path,'7accc397d4ac387468b09489bdaff9d82bfac4ca6a7e339b8fbb2167edf9c1c0')]:
    assert hashlib.sha256(file.read_bytes()).hexdigest()==digest
    print(file.name,digest)

def scalar(b,s,xs):
    history=[]
    for x in xs:
        accepted=0<x<=min(s,b)
        if accepted: b-=x
        history.append((accepted,b))
    return history,b

def by_blocks(b,s,xs,i):
    out=[]
    for ys in (xs[:i],xs[i:]):
        if not ys: continue
        if any(not 1<=x<=s for x in ys) or sum(ys)>b:
            # Complementary reference. Track only the sum of successful requests.
            booked=0
            for x in ys:
                ok=x!=0 and x<=s and booked+x<=b
                if ok: booked+=x
                out.append((ok,b-booked))
            b-=booked
        elif min(ys)==max(ys):
            out.extend((True,b-j*ys[0]) for j in range(1,len(ys)+1))
            b-=len(ys)*ys[0]
        else:
            out.extend((True,b-v) for v in itertools.accumulate(ys))
            b-=sum(ys)
    return out,b

runs=splits=fit=constant=0
for n in range(6):
    for xs in itertools.product(range(5),repeat=n):
        for s in range(1,5):
            for b in range(11):
                ref=scalar(b,s,xs)
                runs+=1
                for i in range(n+1):
                    assert by_blocks(b,s,xs,i)==ref,(b,s,xs,i)
                    splits+=1
                if n and all(0<x<=s for x in xs) and sum(xs)<=b:
                    fit+=1
                    assert ref[0]==[(True,b-sum(xs[:i])) for i in range(1,n+1)]
                if n and 0<xs[0]<=s and len(set(xs))==1:
                    constant+=1
                    k=min(b//xs[0],n)
                    assert ref[0]==[(i<=k,b-xs[0]*min(i,k)) for i in range(1,n+1)]
print('finite: batches',runs,'split comparisons',splits,'nonempty fits',fit,'uniform valid',constant)
assert scalar(5,10,[7,4,1])==([(False,5),(True,1),(True,0)],0)
print('stop-at-first-hold disproved: cap=5 single=10 [7,4,1] => hold, accept, accept')

with tempfile.TemporaryDirectory() as d:
    path=pathlib.Path(d)/'guard.cnf'
    # f is enabled exactly when scope, ID uniqueness, item checks and total pass.
    # Falsification query: f AND (at least one gate does not pass).
    path.write_text('p cnf 5 7\n-5 1 0\n-5 2 0\n-5 3 0\n-5 4 0\n-1 -2 -3 -4 5 0\n5 0\n-1 -2 -3 -4 0\n')
    r=subprocess.run([str(cadical),'-q',str(path)],capture_output=True)
    assert r.returncode==20 and b'UNSATISFIABLE' in r.stdout
    print('CaDiCaL: guard and failed prerequisite UNSAT')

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
run(ctx,b'(declare-const b Int)(declare-const x Int)(declare-const y Int)(assert (and (>= b 0) (>= x 0) (>= y 0)))')
for label,term in [
 ('split fit','(= (<= (+ x y) b) (and (<= x b) (<= y (- b x))))'),
 ('suffix debit','(=> (<= (+ x y) b) (= (- (- b x) y) (- b (+ x y))))'),
 *[(f'prefix bound {k} bits',f'(=> (and (< b {2**k}) (<= (+ x y) b)) (and (< x {2**k}) (< (+ x y) {2**k}) (>= (- b x y) 0)))') for k in (32,53,64,256)]]:
    result=run(ctx,f'(push)(assert (not {term}))(check-sat)(pop)'.encode())
    assert result.strip()==b'unsat'
    print('counterexample',label,'UNSAT')
