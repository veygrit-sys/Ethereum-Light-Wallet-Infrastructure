"""Exact finite oracle, focused SAT checks, and a same-input CPU benchmark."""

import argparse
from collections import Counter
import ctypes
import itertools
import json
from pathlib import Path
from statistics import median
import subprocess
from tempfile import TemporaryDirectory
from time import perf_counter_ns
import tracemalloc
from fractions import Fraction

from route_audit import Counts, bounds, reconcile


def fixture(entries):
    roster = list(range(len(entries)))
    evidence = [(i, route) for i, route in enumerate(entries) if route is not None]
    return roster, evidence


def finite_check():
    configurations = completions = 0
    for size in range(6):
        for entries in itertools.product(("protected", "direct", "unknown", None), repeat=size):
            counts = reconcile(*fixture(entries))
            unknown = tuple(i for i, route in enumerate(entries) if route in ("unknown", None))
            for cap in range(4):
                rates = set()
                for additional in range(cap + 1):
                    total = size + additional
                    if total == 0:
                        continue
                    for assignment in itertools.product((0, 1), repeat=len(unknown) + additional):
                        resolved = dict(zip(unknown, assignment))
                        protected = sum(resolved.get(i, route == "protected")
                                        for i, route in enumerate(entries))
                        rates.add(Fraction(protected + sum(assignment[len(unknown):]), total))
                        completions += 1
                expected = (min(rates), max(rates)) if rates else None
                assert bounds(counts, max_unlisted=cap) == expected
                configurations += 1
    return configurations, completions


def malformed_check():
    tests = [
        ([1, 1], []),
        ([1], [(1, "protected"), (1, "protected")]),
        ([1], [(1, "protected"), (1, "direct")]),
        ([1], [(2, "protected")]),
        ([1], [(1, "invalid")]),
    ]
    for roster, evidence in tests:
        try:
            reconcile(roster, evidence)
        except ValueError:
            continue
        raise AssertionError("malformed input accepted")
    assert bounds(Counts(0, 0, 0), max_unlisted=0) is None
    assert bounds(Counts(7, 1, 2), max_unlisted=None) is None
    assert bounds(Counts(7, 1, 2), max_unlisted=0) == (Fraction(7, 10), Fraction(9, 10))
    assert bounds(Counts(7, 1, 2), max_unlisted=2) == (Fraction(7, 12), Fraction(11, 12))
    return len(tests)


def sat_check(solver):
    # Variables 1–4 are protected outcomes for unresolved attempts.
    # Variables 5–6 indicate whether the two possible unlisted attempts exist.
    checks = [("below", False), ("lower_endpoint", True),
              ("upper_endpoint", True), ("above", False)]
    results = {}
    with TemporaryDirectory() as temp_dir:
        cnf = Path(temp_dir) / "completion.cnf"
        for claim, expected_sat in checks:
            clauses = []
            for bits in itertools.product((0, 1), repeat=6):
                total = 10 + bits[4] + bits[5]
                yes = 7 + bits[0] + bits[1] + bits[2] * bits[4] + bits[3] * bits[5]
                predicates = {
                    "below": 12 * yes < 7 * total,
                    "lower_endpoint": 12 * yes == 7 * total,
                    "upper_endpoint": 12 * yes == 11 * total,
                    "above": 12 * yes > 11 * total,
                }
                if not predicates[claim]:
                    clauses.append(" ".join(str(-i if bit else i)
                                            for i, bit in enumerate(bits, 1)) + " 0\n")
            cnf.write_text(f"p cnf 6 {len(clauses)}\n" + "".join(clauses))
            result = subprocess.run([solver, str(cnf)], check=False, capture_output=True,
                                    text=True)
            assert result.returncode == (10 if expected_sat else 20), result
            results[claim] = "SAT" if expected_sat else "UNSAT"
    return results


def smt_check(library):
    z3 = ctypes.CDLL(library)
    ptr = ctypes.c_void_p
    z3.Z3_get_full_version.restype = ctypes.c_char_p
    z3.Z3_mk_config.restype = ptr
    z3.Z3_mk_context.argtypes = [ptr]
    z3.Z3_mk_context.restype = ptr
    z3.Z3_del_config.argtypes = [ptr]
    z3.Z3_del_context.argtypes = [ptr]
    z3.Z3_eval_smtlib2_string.argtypes = [ptr, ctypes.c_char_p]
    z3.Z3_eval_smtlib2_string.restype = ctypes.c_char_p
    base = """
(set-logic QF_LIA)
(declare-const unknown_yes Int)
(declare-const unlisted Int)
(declare-const unlisted_yes Int)
(assert (and (<= 0 unknown_yes) (<= unknown_yes 2)))
(assert (and (<= 0 unlisted) (<= unlisted 2)))
(assert (and (<= 0 unlisted_yes) (<= unlisted_yes unlisted)))
(define-fun n () Int (+ 10 unlisted))
(define-fun yes () Int (+ 7 unknown_yes unlisted_yes))
"""
    claims = [
        ("below", "(< (* 12 yes) (* 7 n))", "unsat"),
        ("lower_endpoint", "(= (* 12 yes) (* 7 n))", "sat"),
        ("upper_endpoint", "(= (* 12 yes) (* 11 n))", "sat"),
        ("above", "(> (* 12 yes) (* 11 n))", "unsat"),
    ]
    results = {}
    for name, predicate, expected in claims:
        config = z3.Z3_mk_config()
        context = z3.Z3_mk_context(config)
        z3.Z3_del_config(config)
        try:
            query = f"{base}(assert {predicate})(check-sat)"
            actual = z3.Z3_eval_smtlib2_string(context, query.encode()).decode().strip()
            assert actual == expected, (name, actual)
            results[name] = actual.upper()
        finally:
            z3.Z3_del_context(context)
    return {"version": z3.Z3_get_full_version().decode(), "claims": results}


def scan_reference(roster, evidence):
    tally = Counter()
    for attempt_id in roster:
        route = next((r for i, r in evidence if i == attempt_id), "unknown")
        tally[route] += 1
    return Counts(tally["protected"], tally["direct"], tally["unknown"])


def benchmark():
    entries = ["protected", None, "direct", "unknown"] * 512
    inputs = fixture(entries)
    measurements = {}
    counts = Counts(512, 512, 1024)
    for function in (scan_reference, reconcile):
        assert function(*inputs) == counts
        elapsed = []
        for _ in range(9):
            start = perf_counter_ns()
            assert function(*inputs) == counts
            elapsed.append(perf_counter_ns() - start)
        tracemalloc.start()
        assert function(*inputs) == counts
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        measurements[function.__name__] = {"median_ns": median(elapsed), "peak_traced_bytes": peak}
    return {"roster_rows": 2048, "evidence_rows": 1536, "runs": 9, **measurements}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--cadical", required=True)
    parser.add_argument("--z3-library", required=True)
    args = parser.parse_args()
    configurations, completions = finite_check()
    result = {
        "case": "PW-A02-01-10",
        "scope": "offline_synthetic",
        "finite_configurations": configurations,
        "finite_completions": completions,
        "malformed_rejected": malformed_check(),
        "sat": sat_check(args.cadical),
        "smt": smt_check(args.z3_library),
        "benchmark": benchmark(),
    }
    print(json.dumps(result, indent=2))
