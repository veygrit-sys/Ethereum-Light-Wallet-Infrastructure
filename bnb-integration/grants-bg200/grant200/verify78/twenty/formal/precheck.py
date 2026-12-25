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

def reference(cap, single, rows):
    kept=[]
    hist=[]
    for row in rows:
        ident, to, value, scope, valid = row
        if any(ident==old[0] for old in kept): code=1
        elif not scope: code=2
        elif not valid or to not in (2,9): code=3
        elif not 0<value<=single or sum(r[2] for r in kept)+value>cap: code=4
        else: code=0;kept.append(row)
        hist.append((code,cap-sum(r[2] for r in kept)))
    return hist,kept

def fast(cap,single,remaining,seen,rows):
    kept=[]
    hist=[]
    for row in rows:
        ident, to, value, scope, valid = row
        status=(1 if ident in seen else 2 if not scope else 3 if not (to in {2,9} and valid)
                else 0 if 0<value<=min(single,remaining) else 4)
        if not status:
            seen.add(ident)
            remaining-=value
            kept.append(row)
        hist.append((status,remaining))
    return hist,kept,remaining,seen

pool=[(ident,to,x,scope,valid) for ident in (12,1007)
    for to,x,scope,valid in [(2,0,1,1),(2,1,1,1),(9,2,1,1),(9,5,1,1),(1,1,1,1),(1,2,0,1),(2,1,1,0)]]
count=splits=0
out=[0]*5
for n in range(4):
    for rows in itertools.product(pool,repeat=n):
        for s in (1,2,5):
            for cap in range(5):
                ref,res=reference(cap,s,rows)
                count+=1
                for status,_ in ref:out[status]+=1
                for k in range(n+1):
                    a,b,left,seen=fast(cap,s,cap,set(),rows[:k])
                    c2,d,final,used=fast(cap,s,left,seen,rows[k:])
                    assert (a+c2,b+d)==(ref,res)
                    assert final==cap-sum(row[2] for row in res)
                    assert used=={row[0] for row in res}
                    splits+=1
print('ordered batches',count,'splits',splits,'accept/replay/scope/policy/budget',*out)
for label,rows,expect in [
 ('held ID stays fresh',[(12,1,1,1,1),(12,2,1,1,1)],[3,0]),
 ('replay overrides bad scope',[(12,2,1,1,1),(12,1,1,0,0)],[0,1]),
 ('do not stop on cap failure',[(12,2,5,1,1),(1007,2,1,1,1)],[4,0])]:
    assert [x[0] for x in reference(2,5,rows)[0]]==expect
    print(label,expect)

# 1 already accepted, 2 in scope, 3 valid and allowed, 4 amount fits,
# 5 admit, 6 ID is remembered in successor ledger.
terms=['-5 -1','-5 2','-5 3','-5 4','1 -2 -3 -4 5','-1 6','-5 6','1 5 -6']
with tempfile.TemporaryDirectory() as d:
    path=pathlib.Path(d)/'gate.cnf'
    for title,assume in [('duplicate accepted',['1','5']),('hold consumed fresh ID',['-1','-5','6']),
                         ('accepted ID forgotten',['5','-6']),('eligible but held',['-1','2','3','4','-5'])]:
        clauses=terms+assume
        path.write_text(f'p cnf 6 {len(clauses)}\n'+''.join(x+' 0\n' for x in clauses))
        r=subprocess.run([str(cadical),'-q',str(path)],capture_output=True)
        assert r.returncode==20 and b'UNSATISFIABLE' in r.stdout
        print('CaDiCaL',title,'UNSAT')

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
assert not run(ctx,b'(set-logic QF_LIA)(declare-const b Int)(declare-const s Int)(declare-const x Int)(declare-const u Int)(assert (and (>= u 0) (>= b u) (>= s 0) (>= x 0)))').strip()
goals=[('guard','(= (and (> x 0) (<= x s) (<= (+ u x) b)) (and (> x 0) (<= x (ite (<= s (- b u)) s (- b u)))))'),
       ('accepted ledger','(=> (<= x (- b u)) (and (= (- b (+ u x)) (- (- b u) x)) (<= (+ u x) b)))')]
for k in [32,53,64,128,256]:
    bound=2**k
    goals.append((f'width {k}',f'(=> (and (< b {bound}) (<= x (- b u))) (and (< (+ u x) {bound}) (>= (- b u x) 0) (< (- b u x) {bound})))'))
for label,term in goals:
    result=run(ctx,f'(push)(assert (not {term}))(check-sat)(pop)'.encode())
    assert result.strip()==b'unsat'
    print('Z3',label,'counterexample UNSAT')

# Digit subtraction with incoming and outgoing borrow. Compare with exact
# subtraction for small bases before checking representative fixed widths.
digits=0
for base in (2,3,10,16):
    for x,y in itertools.product(range(base**2),repeat=2):
        for c0 in (0,1):
            d0=x%base-y%base-c0
            c1=int(d0<0)
            d1=x//base-y//base-c1
            c2=int(d1<0)
            z0=d0+base*c1
            z1=d1+base*c2
            assert 0<=z0<base and 0<=z1<base
            assert z1*base+z0==x-y-c0+c2*base**2
            digits+=1
print('two-limb subtraction with incoming borrow',digits)
for base in (10,10**9,2**32,2**64):
    query=f'''(push)
    (declare-const lo Int)(declare-const rhs Int)(declare-const cin Int)
    (assert (and (<= 0 lo) (< lo {base}) (<= 0 rhs) (< rhs {base}) (<= 0 cin) (<= cin 1)))
    (define-fun z () Int (- lo rhs cin))
    (define-fun cout () Int (ite (< z 0) 1 0))
    (define-fun digit () Int (+ z (* {base} cout)))
    (assert (not (and (<= 0 digit) (< digit {base}) (= (+ lo (* {base} cout)) (+ rhs cin digit)))))
    (check-sat)(pop)'''
    assert run(ctx,query.encode()).strip()==b'unsat'
    print('Z3 borrow',base,'counterexample UNSAT')
