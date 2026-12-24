"""Offline comparison of N3 per-attempt and all-attempts-per-operation bounds."""

import itertools
import json
from fractions import Fraction
from statistics import median
from time import perf_counter_ns
import tracemalloc


def operation_bounds(operations, dispatched, *, max_unlisted):
    """Return exact operation-rate bounds under a fixed, complete operation roster."""
    if len(set(operations)) != len(operations):
        raise ValueError("duplicate operation")
    if type(max_unlisted) is not int or max_unlisted < 0:
        raise ValueError("this model requires a nonnegative finite cap")
    # 0 = all known protected, 1 = unresolved, 2 = known direct.
    route_value = {"protected": 0, "unknown": 1, "direct": 2}
    summaries = dict.fromkeys(operations, -1)
    attempt_ids = set()
    for attempt, operation, route in dispatched:
        if attempt in attempt_ids or operation not in summaries or route not in route_value:
            raise ValueError("unreconciled dispatched attempt")
        attempt_ids.add(attempt)
        summaries[operation] = max(summaries[operation], route_value[route])
    if -1 in summaries.values():
        raise ValueError("operation lacks a registered dispatched attempt")
    if not operations:
        return None
    clean = sum(state == 0 for state in summaries.values())
    exclude = sum(state == 2 for state in summaries.values())
    return Fraction(max(0, clean - max_unlisted), len(operations)), Fraction(
        len(operations) - exclude, len(operations))


def reference(operations, dispatched, max_unlisted):
    clean = []
    unknown = []
    for operation in operations:
        routes = {r for _, owner, r in dispatched if owner == operation}
        if "direct" in routes:
            continue
        (unknown if "unknown" in routes else clean).append(operation)
    if not operations:
        return None
    return Fraction(max(0, len(clean) - max_unlisted), len(operations)), Fraction(
        len(clean) + len(unknown), len(operations))


def possible_rates(routes, cap):
    size = len(routes)
    unseen = [i for i, group in enumerate(routes) for route in group if route == "unknown"]
    for statuses in itertools.product((False, True), repeat=len(unseen)):
        failures = {i for i, group in enumerate(routes) if "direct" in group}
        failures.update(i for i, status in zip(unseen, statuses) if not status)
        for k in range(cap + 1):
            for assignments in itertools.product(range(size * 2), repeat=k):
                spoiled = failures | {a // 2 for a in assignments if a % 2 == 1}
                yield Fraction(size - len(spoiled), size)


def finite_test():
    checked = completions = 0
    states = ("protected", "unknown", "direct")
    groups = list(itertools.product(states, repeat=2))
    for size in range(1, 4):
        for routes in itertools.product(groups, repeat=size):
            operations = list(range(size))
            dispatched = [(2 * i + j, i, route)
                          for i, group in enumerate(routes) for j, route in enumerate(group)]
            for cap in range(3):
                exact = set()
                for rate in possible_rates(routes, cap):
                    exact.add(rate)
                    completions += 1
                low, high = operation_bounds(operations, dispatched, max_unlisted=cap)
                assert (low, high) == (min(exact), max(exact))
                assert exact == {Fraction(i, size) for i in range(int(low * size), int(high * size) + 1)}
                checked += 1
    return checked, completions


def negative_controls():
    p, d = "protected", "direct"
    paired = [(0, 0, p), (1, 0, p), (2, 1, d), (3, 1, d)]
    split = [(0, 0, p), (1, 1, p), (2, 0, d), (3, 1, d)]
    assert sorted(row[2] for row in paired) == sorted(row[2] for row in split)
    assert operation_bounds([0, 1], paired, max_unlisted=0) == (Fraction(1, 2),) * 2
    assert operation_bounds([0, 1], split, max_unlisted=0) == (Fraction(0),) * 2
    for roster, rows in [
        ([0, 0], paired), ([0, 1], paired + [paired[0]]),
        ([0], paired), ([0, 1, 2], paired), ([0], [(0, 0, "unrecognized")]),
    ]:
        try:
            operation_bounds(roster, rows, max_unlisted=0)
        except ValueError:
            continue
        raise AssertionError("unreconciled input given a numeric interval")


def benchmark():
    operations = list(range(1024))
    states = ["protected", "unknown", "direct"]
    rows = [(3 * i + j, i, states[(i + j) % 3] if i % 2 else "protected")
            for i in operations for j in range(3)]
    old = lambda: reference(operations, rows, 10)
    new = lambda: operation_bounds(operations, rows, max_unlisted=10)
    assert old() == new()
    result = {"operations": len(operations), "attempts": len(rows), "repeats": 9}
    for label, run in (("scan", old), ("indexed", new)):
        run()
        times = []
        for _ in range(9):
            t = perf_counter_ns()
            run()
            times.append(perf_counter_ns() - t)
        tracemalloc.start()
        run()
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        result[label] = {"median_ns": median(times), "peak_traced_bytes": peak}
    return result


if __name__ == "__main__":
    checked, completions = finite_test()
    negative_controls()
    print(json.dumps({"id": "PW-A02-01-10", "synthetic_configurations": checked,
                      "synthetic_completions": completions, "rejected_malformed_inputs": 5,
                      "same_counts_different_groups": True, "benchmark": benchmark()}, indent=2))
