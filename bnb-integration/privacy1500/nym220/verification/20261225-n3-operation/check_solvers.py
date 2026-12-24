"""Check bounds for two clean, one ambiguous, and one direct operation."""

import argparse
import ctypes
import itertools
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


def cadical(program, requested):
    # Variables denote whether each of the two clean and one ambiguous operation succeeds.
    clauses = ["1 2 0"]
    for values in itertools.product((False, True), repeat=3):
        if sum(values) != requested:
            clauses.append(" ".join(str(-i if value else i)
                                    for i, value in enumerate(values, 1)) + " 0")
    with TemporaryDirectory() as directory:
        path = Path(directory) / "case.cnf"
        path.write_text(f"p cnf 3 {len(clauses)}\n" + "\n".join(clauses) + "\n")
        run = subprocess.run([program, path], capture_output=True, text=True)
    return {10: "SAT", 20: "UNSAT"}[run.returncode]


def smt(lib, requested):
    z3 = ctypes.CDLL(lib)
    pointer = ctypes.c_void_p
    z3.Z3_mk_config.restype = pointer
    z3.Z3_mk_context.argtypes = [pointer]
    z3.Z3_mk_context.restype = pointer
    z3.Z3_del_config.argtypes = [pointer]
    z3.Z3_del_context.argtypes = [pointer]
    z3.Z3_eval_smtlib2_string.argtypes = [pointer, ctypes.c_char_p]
    z3.Z3_eval_smtlib2_string.restype = ctypes.c_char_p
    configuration = z3.Z3_mk_config()
    context = z3.Z3_mk_context(configuration)
    z3.Z3_del_config(configuration)
    try:
        model = f"""
(set-logic QF_LIA)
(declare-const spoiled Int)
(declare-const resolved Int)
(assert (and (<= 0 spoiled) (<= spoiled 1)))
(assert (and (<= 0 resolved) (<= resolved 1)))
(assert (= (+ (- 2 spoiled) resolved) {requested}))
(check-sat)
"""
        return z3.Z3_eval_smtlib2_string(context, model.encode()).decode().strip().upper()
    finally:
        z3.Z3_del_context(context)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--cadical", required=True)
    parser.add_argument("--z3-library", required=True)
    options = parser.parse_args()
    result = {}
    for size in range(5):
        expected = "SAT" if size in (1, 2, 3) else "UNSAT"
        sat = cadical(options.cadical, size)
        z3 = smt(options.z3_library, size)
        assert sat == z3 == expected
        result[size] = {"CaDiCaL": sat, "Z3": z3}
    print(json.dumps(result, indent=2))
