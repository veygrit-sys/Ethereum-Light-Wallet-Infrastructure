"""Cross-check admissible missing counts in one synthetic stratified ledger."""
import argparse
import ctypes
from itertools import combinations
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


def limit(variables, k):
    return [[-j for j in subset] for subset in combinations(variables, k + 1)]


def at_least(variables, k):
    return [list(subset) for subset in combinations(variables, len(variables) - k + 1)]


def run_sat(binary, threshold, exact, use_group, use_global):
    slots = tuple(range(1, 6))
    clauses = at_least(slots, threshold)
    if exact:
        clauses += limit(slots, threshold)
    if use_group:
        clauses += limit(slots[:2], 1)
    if use_global:
        clauses += limit(slots, 2)
    with TemporaryDirectory() as tmp:
        formula = Path(tmp) / "strata.cnf"
        header = f"p cnf {len(slots)} {len(clauses)}\n"
        formula.write_text(header + "".join(" ".join(map(str, c)) + " 0\n" for c in clauses))
        code = subprocess.run([binary, formula], capture_output=True).returncode
        return {10: "sat", 20: "unsat"}[code]


def run_smt(library, threshold, exact, use_group, use_global):
    lib = ctypes.CDLL(library)
    pointer = ctypes.c_void_p
    lib.Z3_mk_config.restype = pointer
    lib.Z3_mk_context.argtypes = [pointer]
    lib.Z3_mk_context.restype = pointer
    lib.Z3_del_config.argtypes = [pointer]
    lib.Z3_del_context.argtypes = [pointer]
    lib.Z3_eval_smtlib2_string.argtypes = [pointer, ctypes.c_char_p]
    lib.Z3_eval_smtlib2_string.restype = ctypes.c_char_p
    conf = lib.Z3_mk_config()
    ctx = lib.Z3_mk_context(conf)
    lib.Z3_del_config(conf)
    a_cap = 1 if use_group else 2
    constraints = [
        "(set-logic QF_LIA)",
        "(declare-const a Int)",
        "(declare-const b Int)",
        "(assert (and (<= 0 a) (<= 0 b) (<= b 3)))",
        f"(assert (<= a {a_cap}))",
        f"(assert ({'=' if exact else '>='} (+ a b) {threshold}))",
    ]
    if use_global:
        constraints.append("(assert (<= (+ a b) 2))")
    constraints.append("(check-sat)")
    try:
        return lib.Z3_eval_smtlib2_string(ctx, "\n".join(constraints).encode()).decode().strip()
    finally:
        lib.Z3_del_context(ctx)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cadical", required=True)
    parser.add_argument("--z3-library", required=True)
    args = parser.parse_args()
    result = {}
    for name, threshold, exact, group, global_cap, expected in (
        ("no_pending", 0, True, True, True, "sat"),
        ("joint_boundary", 2, True, True, True, "sat"),
        ("joint_excess", 3, False, True, True, "unsat"),
        ("without_global_cap", 4, True, True, False, "sat"),
        ("above_group_sum", 5, False, True, False, "unsat"),
        ("without_group_cap", 5, True, False, False, "sat"),
    ):
        a = run_sat(args.cadical, threshold, exact, group, global_cap)
        b = run_smt(args.z3_library, threshold, exact, group, global_cap)
        assert a == b == expected, (name, a, b)
        result[name] = {"CaDiCaL": a, "Z3": b}
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
