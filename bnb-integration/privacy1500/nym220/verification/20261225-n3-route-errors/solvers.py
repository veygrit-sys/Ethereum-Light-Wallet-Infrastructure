"""Compare SAT indicators and independently encoded SMT counts."""
import argparse
import ctypes as c
from itertools import combinations
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


def at_most(literals, bound):
    return [[-s for s in group] for group in combinations(literals, bound+1)]


def sat(binary, target):
    p, d, all_ids = (1,2,3), (4,5), tuple(range(1,7))
    clauses = at_most(tuple(-s for s in p), 1) + at_most(d, 1)
    clauses += at_most(all_ids, target) + at_most(tuple(-s for s in all_ids), 6-target)
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "route.cnf"
        path.write_text(f"p cnf 6 {len(clauses)}\n" + "".join(
            " ".join(map(str, row)) + " 0\n" for row in clauses))
        x = subprocess.run([binary, path], capture_output=True)
        return {10:"sat",20:"unsat"}[x.returncode]


def smt(so,target):
    lib = c.CDLL(so)
    lib.Z3_mk_config.restype = c.c_void_p
    lib.Z3_mk_context.argtypes = [c.c_void_p]
    lib.Z3_mk_context.restype = c.c_void_p
    lib.Z3_del_config.argtypes = [c.c_void_p]
    lib.Z3_del_context.argtypes = [c.c_void_p]
    lib.Z3_eval_smtlib2_string.argtypes = [c.c_void_p,c.c_char_p]
    lib.Z3_eval_smtlib2_string.restype = c.c_char_p
    conf = lib.Z3_mk_config()
    ctx = lib.Z3_mk_context(conf)
    lib.Z3_del_config(conf)
    formula = f"""(set-logic QF_LIA)
(declare-const a Int)
(declare-const b Int)
(declare-const c Int)
(assert (and (<= 2 a) (<= a 3) (<= 0 b) (<= b 1) (<= 0 c) (<= c 1)))
(assert (= (+ a b c) {target}))
(check-sat)
"""
    try:
        return lib.Z3_eval_smtlib2_string(ctx,formula.encode()).decode().strip()
    finally:
        lib.Z3_del_context(ctx)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--cadical",required=True)
    p.add_argument("--z3-library",required=True)
    args=p.parse_args()
    result={}
    for k in range(7):
        a,b=sat(args.cadical,k),smt(args.z3_library,k)
        assert a==b==("sat" if 2<=k<=5 else "unsat")
        result[k]=[a,b]
    print(json.dumps(result,indent=2))
