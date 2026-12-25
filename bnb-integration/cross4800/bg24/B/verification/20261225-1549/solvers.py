"""Reproduce the arithmetic equivalence in SMT and the boundary in finite SAT."""
import ctypes
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile


def smt(library):
    z3 = ctypes.CDLL(library)
    pointer = ctypes.c_void_p
    z3.Z3_mk_config.restype = pointer
    z3.Z3_mk_context.argtypes = [pointer]
    z3.Z3_mk_context.restype = pointer
    z3.Z3_del_config.argtypes = [pointer]
    z3.Z3_del_context.argtypes = [pointer]
    z3.Z3_eval_smtlib2_string.argtypes = [pointer, ctypes.c_char_p]
    z3.Z3_eval_smtlib2_string.restype = ctypes.c_char_p
    config = z3.Z3_mk_config()
    context = z3.Z3_mk_context(config)
    z3.Z3_del_config(config)
    problem = b"""(set-logic QF_LIA)
(declare-const n Int)
(declare-const base Int)
(declare-const miss Int)
(declare-const setup Int)
(assert (and (> n 0) (> base 0) (>= miss 0) (>= setup 0)))
(define-fun original () Bool
  (<= (* 10 (+ (* 256 n) (* 1024 miss) setup)) (* 7 (+ (* 256 n) (* 1024 base)))))
(define-fun simplified () Bool (<= (+ (* 768 n) (* 10240 miss) (* 10 setup)) (* 7168 base)))
(push)
(assert (xor original simplified))
(check-sat)
(pop)
(assert (and (= n 8) (= base 8) (= miss 5) (= setup 1) (not original)))
(check-sat)
"""
    try:
        return z3.Z3_eval_smtlib2_string(context, problem).decode().split()
    finally:
        z3.Z3_del_context(context)


def sat(solver, expect_pass):
    clauses = []
    for bits in product((0, 1), repeat=2):
        extra_retry, extra_byte = bits
        fixed, saved_boundary = 8 * 256, 5 * 1024
        before, after = fixed + 8 * 1024, fixed + saved_boundary + 1024 * extra_retry + extra_byte
        admissible = bool(extra_retry or extra_byte) and (10 * after <= 7 * before) == expect_pass
        if not admissible:
            clauses.append(" ".join(str(-i if bit else i) for i, bit in enumerate(bits, 1)) + " 0")
    with tempfile.TemporaryDirectory() as work:
        path = Path(work) / "test.cnf"
        path.write_text(f"p cnf 2 {len(clauses)}\n" + "\n".join(clauses) + "\n")
        run = subprocess.run([solver, "-q", path], capture_output=True, timeout=10)
    return {10: "sat", 20: "unsat"}[run.returncode]


if __name__ == "__main__":
    status = {"smt": smt(sys.argv[1]), "bounded_sat": [sat(sys.argv[2], True), sat(sys.argv[2], False)]}
    assert status["smt"] == status["bounded_sat"] == ["unsat", "sat"]
    print(json.dumps(status))
