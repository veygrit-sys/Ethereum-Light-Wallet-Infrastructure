"""Compare coverage journals over a synthetic, independently closed roster."""
from itertools import combinations
import json
from statistics import median
from time import perf_counter_ns
import tracemalloc


def marked(size, left, right, dense=False):
    if size is None:
        return None
    if type(size) is not int or size < 0:
        raise ValueError("invalid roster")
    if dense:
        flags = bytearray(size)
        intersection = union = 0
        for bit, side in enumerate((left, right)):
            mark = 1 << bit
            for k in side:
                if type(k) is not int or not 0 <= k < size:
                    raise ValueError("invalid key")
                old = flags[k]
                if old & mark:
                    raise ValueError("duplicate within a journal")
                flags[k] = old | mark
                union += not old
                intersection += bool(old)
    else:
        journals = []
        for side in (left, right):
            local = set()
            for k in side:
                if type(k) is not int or not 0 <= k < size or k in local:
                    raise ValueError("invalid or duplicate key")
                local.add(k)
            journals.append(local)
        a, b = journals
        intersection = len(a & b)
        union = len(a) + len(b) - intersection
    return intersection, size - union


def run():
    pairs = 0
    extrema = 0
    for size in range(8):
        roster = set(range(size))
        subsets = [p for k in range(size + 1) for p in combinations(range(size), k)]
        by_count = {}
        for a in subsets:
            for b in subsets:
                exact = sum(i in a and i in b for i in roster), sum(i not in a and i not in b for i in roster)
                assert marked(size, a, b) == exact == marked(size, a, b, True)
                by_count.setdefault((len(a), len(b)), set()).add(exact[1])
                pairs += 1
        for (a, b), missing in by_count.items():
            assert missing == set(range(max(0, size - a - b), size - max(a, b) + 1))
            extrema += 1
    assert marked(None, (0,), (0,)) is None
    for a, b in (((0, 0), ()), ((0,), (4,)), ((False,), ())):
        for dense in (False, True):
            try:
                marked(4, a, b, dense)
            except ValueError:
                continue
            raise AssertionError((a,b))
    assert marked(4, (0, 1), (2, 3)) == (0, 0)
    assert marked(4, (0, 1), (0, 1)) == (2, 2)
    return {"roster_pairs": pairs, "cardinality_cases": extrema, "invalid_inputs": 3,
            "example_same_counts_missing": [0, 2]}


def bench():
    n = 100_000
    a = tuple(range(0, n, 2))
    b = tuple(range(0, n, 3))
    expect = marked(n, a, b)
    result = {"rows": len(a) + len(b), "roster": n, "runs": 7}
    for tag, dense in (("sets", False), ("bitmap", True)):
        ns = []
        for _ in range(7):
            start = perf_counter_ns()
            exact = marked(n, a, b, dense)
            ns.append(perf_counter_ns() - start)
            assert exact == expect
        tracemalloc.start()
        assert marked(n, a, b, dense) == expect
        peak = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
        result[tag] = {"median_ns": median(ns), "peak_traced_bytes": peak}
    return result


if __name__ == "__main__":
    import sys
    print(json.dumps(bench() if "--bench" in sys.argv else run(), indent=2))
