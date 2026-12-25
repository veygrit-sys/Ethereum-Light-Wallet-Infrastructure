"""Independent solver models for an illustrative finite bound."""
import ctypes as c
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile


def smt(libfile):
    lib = c.CDLL(libfile)
    lib.Z3_mk_config.restype = c.c_void_p
    lib.Z3_mk_context.argtypes = [c.c_void_p]
    lib.Z3_mk_context.restype = c.c_void_p
    lib.Z3_del_config.argtypes = [c.c_void_p]
    lib.Z3_del_context.argtypes = [c.c_void_p]
    lib.Z3_eval_smtlib2_string.argtypes = [c.c_void_p, c.c_char_p]
    lib.Z3_eval_smtlib2_string.restype = c.c_char_p
    config = lib.Z3_mk_config()
    ctx = lib.Z3_mk_context(config)
    lib.Z3_del_config(config)
    # Registered p=2,d=1,u=1; missing cap=4, each missing class at least 1.
    # The closed endpoints are 3/8 and 6/8. Products have constant coefficients.
    src = '''(set-logic QF_LIA)
(declare-const a Int)
(declare-const b Int)
(declare-const u Int)
(assert (and (>= a 1) (>= b 1) (<= (+ a b) 4) (>= u 0) (<= u 1)))
(push)
(assert (< (* 8 (+ 2 a u)) (* 3 (+ 4 a b))))
(check-sat)
(pop)
(push)
(assert (> (* 8 (+ 2 a u)) (* 6 (+ 4 a b))))
(check-sat)
(pop)
(push)
(assert (= (* 8 (+ 2 a u)) (* 3 (+ 4 a b))))
(check-sat)
(pop)
(assert (= (* 8 (+ 2 a u)) (* 6 (+ 4 a b))))
(check-sat)
'''
    try:
        return lib.Z3_eval_smtlib2_string(ctx, src.encode()).decode().split()
    finally:
        lib.Z3_del_context(ctx)


def sat(cadical):
    # Each missing slot is absent, protected or direct (two bits).
    # Block disallowed assignments and test the two inequalities and endpoints.
    predicates = [lambda x,y:x<y,lambda x,y:x>2*y,lambda x,y:x==y,lambda x,y:x==2*y]
    result = []
    for predicate in predicates:
        clauses = []
        for bits in product((0,1),repeat=9):
            a,b,u = sum(bits[0:8:2]),sum(bits[1:8:2]),bits[-1]
            ok = (not any(x and y for x,y in zip(bits[0:8:2],bits[1:8:2]))
                  and a>=1 and b>=1)
            n,t = 2+a+u,4+a+b
            # Compare 8n with 3t or 6t, respectively.
            ok = ok and predicate(8*n,3*t)
            if not ok:
                clauses.append(' '.join(str(-i if v else i) for i,v in enumerate(bits,1))+' 0')
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'case.cnf'
            path.write_text(f'p cnf 9 {len(clauses)}\n'+'\n'.join(clauses)+'\n')
            code=subprocess.run([cadical,'-q',path],capture_output=True).returncode
            result.append({10:'sat',20:'unsat'}[code])
    return result


if __name__=='__main__':
    a=sat(sys.argv[1])
    b=smt(sys.argv[2])
    assert a==b==['unsat','unsat','sat','sat']
    print(json.dumps({'sat':a,'smt':b}))
