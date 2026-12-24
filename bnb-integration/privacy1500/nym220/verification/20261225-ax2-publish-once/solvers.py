"""Check two sequential attempts to publish the same synthetic operation."""
import argparse
import ctypes
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


def sat(solver, retain, twice):
    # 1=first publication, 2=seen at the second attempt, 3=second publication.
    clauses = [[1], [3 if twice else -3], [-3, -2], [2, 3]]
    clauses += [[-1, 2], [-2, 1]] if retain else [[-2]]
    with TemporaryDirectory() as directory:
        path = Path(directory) / "once.cnf"
        prefix = f"p cnf 3 {len(clauses)}\n"
        path.write_text(prefix + "".join(" ".join(map(str, c)) + " 0\n" for c in clauses))
        result = subprocess.run([solver, path], capture_output=True)
    return {10: "SAT", 20: "UNSAT"}[result.returncode]


def smt(library, retain, twice):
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
    extra = "(= second (ite (= first 0) 1 0))" if retain else "(= second 1)"
    source = f"""
(set-logic QF_LIA)
(declare-const first Int)
(declare-const second Int)
(assert (= first 1))
(assert {extra})
(assert (= (+ first second) {2 if twice else 1}))
(check-sat)
"""
    try:
        return z3.Z3_eval_smtlib2_string(context, source.encode()).decode().strip().upper()
    finally:
        z3.Z3_del_context(context)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--cadical", required=True)
    parser.add_argument("--z3-library", required=True)
    args = parser.parse_args()
    result = {}
    for name, retain, twice, expected in (
        ("forget_both", False, True, "SAT"),
        ("retain_both", True, True, "UNSAT"),
        ("retain_one", True, False, "SAT"),
    ):
        a = sat(args.cadical, retain, twice)
        b = smt(args.z3_library, retain, twice)
        assert a == b == expected
        result[name] = {"CaDiCaL": a, "Z3": b}
    print(json.dumps(result, indent=2))
