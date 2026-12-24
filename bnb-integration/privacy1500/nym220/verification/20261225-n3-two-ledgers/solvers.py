"""Cross-check a four-slot roster using bit variables and occupancy counts."""
import argparse
import ctypes as c
from itertools import combinations
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


def exactly(v, n):
    return [[-x for x in t] for t in combinations(v, n + 1)] + [
        list(t) for t in combinations(v, len(v) - n + 1)
    ]


def sat(binary, missing):
    a, b, u = range(1, 5), range(5, 9), range(9, 13)
    clauses = exactly(a, 2) + exactly(b, 2) + exactly(u, 4 - missing)
    for x, y, z in zip(a, b, u):
        clauses.extend(([-x, z], [-y, z], [-z, x, y]))
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "coverage.cnf"
        path.write_text(f"p cnf 12 {len(clauses)}\n" + "".join(
            " ".join(map(str, row)) + " 0\n" for row in clauses))
        return {10: "sat", 20: "unsat"}[subprocess.run([binary, path], capture_output=True).returncode]


def smt(so, missing):
    lib = c.CDLL(so)
    lib.Z3_mk_config.restype = c.c_void_p
    lib.Z3_mk_context.argtypes = [c.c_void_p]
    lib.Z3_mk_context.restype = c.c_void_p
    lib.Z3_del_config.argtypes = [c.c_void_p]
    lib.Z3_del_context.argtypes = [c.c_void_p]
    lib.Z3_eval_smtlib2_string.argtypes = [c.c_void_p, c.c_char_p]
    lib.Z3_eval_smtlib2_string.restype = c.c_char_p
    conf = lib.Z3_mk_config()
    ctx = lib.Z3_mk_context(conf)
    lib.Z3_del_config(conf)
    content = f"""(set-logic QF_LIA)
(declare-const onlyA Int)
(declare-const onlyB Int)
(declare-const both Int)
(assert (and (>= onlyA 0) (>= onlyB 0) (>= both 0)))
(assert (= (+ onlyA both) 2))
(assert (= (+ onlyB both) 2))
(assert (= (+ onlyA onlyB both {missing}) 4))
(check-sat)
"""
    try:
        return lib.Z3_eval_smtlib2_string(ctx, content.encode()).decode().strip()
    finally:
        lib.Z3_del_context(ctx)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--cadical", required=True)
    p.add_argument("--z3-library", required=True)
    args = p.parse_args()
    results = {}
    for missing in range(5):
        a, b = sat(args.cadical, missing), smt(args.z3_library, missing)
        assert a == b == ("sat" if missing <= 2 else "unsat")
        results[missing] = [a,b]
    print(json.dumps(results, indent=2))
