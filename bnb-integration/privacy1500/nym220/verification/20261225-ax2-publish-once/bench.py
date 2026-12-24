"""Isolate the bookkeeping cost of exact in-memory duplicate discovery."""
import json
from statistics import median
from time import perf_counter_ns
import tracemalloc

keys = list(range(6_000)) * 2
events = tuple((i // 6_000, key) for i, key in enumerate(keys))


def linear():
    seen = []
    accepted = []
    for _, key in events:
        if key not in seen:
            seen.append(key)
            accepted.append(key)
    return tuple(accepted)


def indexed():
    seen = set()
    accepted = []
    for _, key in events:
        if key not in seen:
            seen.add(key)
            accepted.append(key)
    return tuple(accepted)


if __name__ == "__main__":
    expected = tuple(range(6_000))
    result = {"events": len(events), "unique": len(expected), "runs": 7, "methods": {}}
    for name, run in (("linear", linear), ("indexed", indexed)):
        timings = []
        assert run() == expected
        for _ in range(7):
            start = perf_counter_ns()
            assert run() == expected
            timings.append(perf_counter_ns() - start)
        tracemalloc.start()
        assert run() == expected
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        result["methods"][name] = {"median_ns": median(timings), "peak_traced_bytes": peak}
    print(json.dumps(result, indent=2))
