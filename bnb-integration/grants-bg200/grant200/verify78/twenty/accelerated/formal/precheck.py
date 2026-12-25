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

# Two adjacent bytes, including every insertion bit and possible prior byte.
probes=0
for old,bit,query,ok in itertools.product(range(256),range(8),range(16),[False,True]):
    table=bytearray([old,255-old])
    before=bool(table[query>>3]&(1<<(query&7)))
    if ok:table[bit>>3]|=1<<(bit&7)
    assert bool(table[query>>3]&(1<<(query&7)))==(before or (ok and query==bit))
    probes+=1
print('byte updates',probes)
def parsed(s):
    return bool(1<=len(s)<=8 and s.isascii() and s.isdigit()
                and (len(s)==1 or s[0]!='0') and int(s)<2**26)
tests=0
for n in range(5):
    for digits in itertools.product('0123456789',repeat=n):
        s=''.join(digits)
        if parsed(s):assert str(int(s))==s
        else:assert n==0 or s.startswith('0')
        tests+=1
for s in ['0','9','67108863','67108864','100000000','000','x','１']:
    assert parsed(s)==(s in ['0','9','67108863'])
    tests+=1
print('canonical keys',tests)
with tempfile.TemporaryDirectory() as d:
    # next = old OR (admitted AND same key)
    base=['-1 4','-2 -3 4','-4 1 2','-4 1 3']
    for name,rules in [('lost old',['1','-4']),('missed add',['2','3','-4']),
                       ('hold pollution',['-1','-2','4']),('neighbor pollution',['-1','-3','4'])]:
        p=pathlib.Path(d)/'update.cnf'
        p.write_text(f'p cnf 4 {len(base+rules)}\n'+''.join(x+' 0\n' for x in base+rules))
        r=subprocess.run([str(cadical),'-q',str(p)],capture_output=True)
        assert r.returncode==20 and b'UNSATISFIABLE' in r.stdout
        print('CaDiCaL',name,'UNSAT')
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
assert not run(ctx,b'(declare-const x Int)(declare-const y Int)(declare-const a Int)(declare-const b Int)(assert (and (<= 0 x) (<= 0 y) (<= 0 a) (< a 10) (<= 0 b) (< b 10)))').strip()
for label,term in [
 ('no alias','(=> (and (= (div x 8) (div y 8)) (= (mod x 8) (mod y 8))) (= x y))'),
 ('slot bound','(=> (< x 67108864) (and (< (mod x 8) 8) (< (div x 8) 8388608)))'),
 ('decimal recovery','(=> (= (+ (* x 10) a) (+ (* y 10) b)) (and (= x y) (= a b)))'),
 ('8-digit range','(=> (< x 10000000) (< (+ (* x 10) a) 4294967296))')]:
    result=run(ctx,f'(push)(assert (not {term}))(check-sat)(pop)'.encode())
    assert result.strip()==b'unsat'
    print('Z3',label,'counterexample UNSAT')
