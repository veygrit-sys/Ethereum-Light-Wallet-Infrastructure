"""Independent SAT and SMT checks for the synthetic display policy."""
import argparse
import ctypes
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


def sat(solver, gated, current):
    # Variables: 1=open, 2=same generation, 3=publication accepted.
    acceptance = ([-3, 1], [-3, 2], [-1, -2, 3]) if gated else ([-3, 1], [-1, 3])
    clauses = [*acceptance, [1], [2 if current else -2], [3]]
    cnf = "p cnf 3 {}\n".format(len(clauses))
    cnf += "".join(" ".join(map(str, clause)) + " 0\n" for clause in clauses)
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "gate.cnf"
        path.write_text(cnf)
        result = subprocess.run([solver, str(path)], capture_output=True)
    return {10: "SAT", 20: "UNSAT"}[result.returncode]


def smt(library, gated, current):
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
    ordering = "(= admitted now)" if current else "(< admitted now)"
    rule = "(and live (= admitted now))" if gated else "live"
    source = f"""
(set-logic QF_LIA)
(declare-const admitted Int)
(declare-const now Int)
(declare-const live Bool)
(assert (>= admitted 0))
(assert {ordering})
(assert live)
(assert {rule})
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
    options = parser.parse_args()
    results = {}
    for name, gated, current, expected in (
        ("open_only_stale", False, False, "SAT"),
        ("gated_stale", True, False, "UNSAT"),
        ("gated_current", True, True, "SAT"),
    ):
        a = sat(options.cadical, gated, current)
        b = smt(options.z3_library, gated, current)
        assert a == b == expected
        results[name] = {"CaDiCaL": a, "Z3": b}
    print(json.dumps(results, indent=2))
