"""Exhaustive independent assignments, witnesses, and same-input resource comparison."""
from itertools import product
import json
from statistics import median
from time import perf_counter_ns
import tracemalloc

from matching import bounds


def reference(clean, ambiguous, slots):
    best = 0
    assignments = 0
    for choices in product(*[sorted(slot) + [None] for slot in slots]):
        assignments += 1
        best = max(best, len(clean.intersection(choices)))
    return (len(clean) - best, len(clean) + len(ambiguous)), assignments


def finite():
    clean, ambiguous, direct = {0, 1, 2}, {3}, {4}
    subsets = [{i for i in clean if mask & (1 << i)} for mask in range(8)]
    total = completions = 0
    for slots in product(subsets, repeat=4):
        expected, count = reference(clean, ambiguous, slots)
        assert bounds(clean, ambiguous, direct, slots) == expected
        total += 1
        completions += count
    assert bounds(clean, ambiguous, direct, [{0, 1}, {0}]) == (1, 4)
    assert bounds(clean, ambiguous, direct, [{0}, {0}]) == (2, 4)
    assert bounds(clean, ambiguous, direct, [{0, 3, 4}]) == (2, 4)
    assert bounds(set(), set(), set(), []) == (0, 0)
    for groups in [(clean, {0}, direct, []), (clean, ambiguous, direct, [{5}])]:
        try:
            bounds(*groups)
        except ValueError:
            continue
        raise AssertionError("unreconciled input")
    return total, completions


def benchmark():
    clean = set(range(9))
    slots = [{i, i + 1, i + 2} for i in range(7)]
    result = {}
    expected, assignments = reference(clean, set(), slots)
    result["candidate_assignments"] = assignments
    for label, run in (("enumeration", lambda: reference(clean, set(), slots)[0]),
                       ("matching", lambda: bounds(clean, set(), set(), slots))):
        assert run() == expected
        times = []
        for _ in range(9):
            start = perf_counter_ns()
            run()
            times.append(perf_counter_ns() - start)
        tracemalloc.start()
        run()
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        result[label] = {"median_ns": median(times), "peak_traced_bytes": peak}
    return result


if __name__ == "__main__":
    graphs, completions = finite()
    print(json.dumps({"graphs": graphs, "assignments": completions, "repeats": 9,
                      "benchmark": benchmark()}, indent=2))
