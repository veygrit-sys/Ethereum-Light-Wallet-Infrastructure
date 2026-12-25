"""Synthetic dispatch-journal audit for independently closed epochs."""
from fractions import Fraction
from itertools import combinations
import json
from statistics import median
from time import perf_counter_ns
import tracemalloc


def missing(closed, rows, dense=False):
    if closed is None:
        return None
    if any(type(size) is not int or size < 0 for size in closed.values()):
        raise ValueError("invalid terminal count")
    seen = {}
    counts = dict.fromkeys(closed, 0)
    for epoch, index in rows:
        if epoch not in closed or type(index) is not int or not 0 <= index < closed[epoch]:
            raise ValueError("out-of-scope attempt")
        if epoch not in seen:
            seen[epoch] = bytearray(closed[epoch]) if dense else set()
        slots = seen[epoch]
        prior = bool(slots[index]) if dense else index in slots
        if prior:
            raise ValueError("duplicate attempt")
        if dense:
            slots[index] = 1
        else:
            slots.add(index)
        counts[epoch] += 1
    return {epoch: size - counts[epoch] for epoch, size in closed.items()}


def subsets(items):
    for n in range(len(items) + 1):
        yield from combinations(items, n)


def verify():
    checked = 0
    for size_a in range(5):
        for size_b in range(5):
            closed = {"a": size_a, "b": size_b}
            domain = [(epoch, i) for epoch, size in closed.items() for i in range(size)]
            for subset in subsets(domain):
                absent = dict.fromkeys(closed, 0)
                for epoch, index in domain:
                    if (epoch, index) not in subset:
                        absent[epoch] += 1
                assert missing(closed, subset) == absent == missing(closed, subset, dense=True)
                checked += 1
    controls = [
        ({"a": -1}, ()),
        ({"a": 2}, (("a", 0), ("a", 0))),
        ({"a": 2}, (("a", 2),)),
        ({"a": 2}, (("b", 0),)),
        ({"a": 2}, (("a", True),)),
    ]
    for closure, rows in controls:
        for dense in (False, True):
            try:
                missing(closure, rows, dense)
            except ValueError:
                continue
            raise AssertionError((closure, rows))
    assert missing(None, ()) is None
    sample = missing({"a": 6, "b": 6}, [("a", i) for i in range(6)] + [("b", i) for i in range(4)])
    denominator = 10 + sum(sample.values())
    return {
        "positions_checked": checked,
        "invalid_inputs_rejected": len(controls),
        "unknown_closure_held": True,
        "example_missing": sample,
        "example_P7_D1_U2": [str(Fraction(7, denominator)), str(1 - Fraction(1, denominator))],
    }


def benchmark():
    closed = dict.fromkeys(range(8), 12500)
    rows = tuple((e, i) for e in closed for i in range(0, closed[e], 2))
    expected = dict.fromkeys(closed, 6250)
    result = {"input_rows": len(rows), "attempt_domain": sum(closed.values()), "runs": 9}
    for name, dense in (("set", False), ("bitmap", True)):
        duration = []
        assert missing(closed, rows, dense) == expected
        for _ in range(9):
            start = perf_counter_ns()
            output = missing(closed, rows, dense)
            duration.append(perf_counter_ns() - start)
            assert output == expected
        tracemalloc.start()
        assert missing(closed, rows, dense) == expected
        peak = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
        result[name] = {"median_ns": median(duration), "peak_traced_bytes": peak}
    return result


if __name__ == "__main__":
    import sys
    print(json.dumps(benchmark() if "--bench" in sys.argv else verify(), indent=2))
