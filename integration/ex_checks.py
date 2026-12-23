"""Independent finite SAT and real SMT checks of the restricted EX03 boundary.
No wallet/network execution; not a proof of broader traffic privacy.
"""
import ctypes as C
import ctypes.util
from itertools import combinations
from sympy import symbols, And, Or, Not, true, false
from sympy.logic.inference import satisfiable

def at_least(bits,k):
    if k<=0:return true
    if k>len(bits):return false
    return Or(*(And(*x) for x in combinations(bits,k)))

def at_most(bits,k):
    if k<0:return false
    if k>=len(bits):return true
    return And(*(Or(*(Not(t) for t in x)) for x in combinations(bits,k+1)))

def sat_check():
    cases=0
    for n in (4,8):
        b=symbols(f'b:{n}')
        for omitted in range(n+1):
            k=n-omitted
            feasible=at_least(b,k)
            # No channel with equal-weight seeds and below k cover decisions.
            assert satisfiable(And(feasible,at_most(b,k-1)),algorithm="dpll2") is False
            assert satisfiable(And(feasible,at_most(b,k)),algorithm="dpll2") is not False
            cases+=2
    return cases

def smt_check():
    path=ctypes.util.find_library("z3")
    if not path: raise RuntimeError("libz3 unavailable")
    z=C.CDLL(path)
    z.Z3_mk_config.restype=C.c_void_p
    z.Z3_mk_context.argtypes=[C.c_void_p];z.Z3_mk_context.restype=C.c_void_p
    z.Z3_del_config.argtypes=[C.c_void_p];z.Z3_del_context.argtypes=[C.c_void_p]
    z.Z3_eval_smtlib2_string.argtypes=[C.c_void_p,C.c_char_p];z.Z3_eval_smtlib2_string.restype=C.c_char_p
    prefix="""(set-logic QF_NRA)
(declare-const p Real)
(declare-const e Real)
(declare-const q0 Real)
(declare-const q16 Real)
(declare-const q32 Real)
(assert (and (> p 0) (< p 1) (>= e 0) (<= e 1)))
(assert (and (>= q0 0) (>= q16 0) (>= q32 0) (= (+ q0 q16 q32) 1)))
(assert (<= (- 1 q32) e))
(define-fun cost () Real (+ (* 32 p) (* (- 1 p) (+ (* 16 q16) (* 32 q32)))))
(define-fun optimum () Real (* 32 (+ p (* (- 1 p) (- 1 e)))))
"""
    def solve(extra):
        cfg=z.Z3_mk_config();ctx=z.Z3_mk_context(cfg);z.Z3_del_config(cfg)
        try:
            out=z.Z3_eval_smtlib2_string(ctx,(prefix+extra+"\n(check-sat)").encode()).decode().strip()
        finally:z.Z3_del_context(ctx)
        return out
    results={
        "strictly_cheaper_counterexample":solve("(assert (< cost optimum))"),
        "equality_witness":solve("(assert (= q32 (- 1 e)))(assert (= q16 0))(assert (= cost optimum))"),
        "positive_middle_length_at_optimum":solve("(assert (= cost optimum))(assert (> q16 0))")
    }
    assert results=={"strictly_cheaper_counterexample":"unsat","equality_witness":"sat","positive_middle_length_at_optimum":"unsat"},results
    return results

if __name__=="__main__":
    import json
    print(json.dumps({"sat_checks":sat_check(),"smt_queries":smt_check(),"scope":"finite seed cardinality; fractional 0/16/32B real model; excludes headers and timing; Lean not executed"},indent=2))
