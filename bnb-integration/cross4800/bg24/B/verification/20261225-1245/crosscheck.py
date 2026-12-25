"""Frozen snapshot lookup, BG24-B01. No proof parsing or network."""
import itertools
import json
from pathlib import Path
import resource
import statistics
import sys
import time
import tracemalloc

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from engine import lookup


def direct(records, requests):
    return [next(value for key, value in records if key == request)
            for request in requests]


def check():
    keys = list(itertools.product((56, 204), (8, 9), (1, 2), (1, 2)))
    values = [0, None, 'absent', 7, *range(8, 20)]
    records = list(zip(keys, values, strict=True))
    requests = keys + keys[::-1] * 2
    mapped = dict(records)
    rows = [(*key, mapped[key], 0) for key in requests]
    expected = direct(records, requests)
    for shared in (False, True):
        assert lookup(rows, shared)[0] == expected
    for dim in range(4):
        pos = next(j for j, k in enumerate(keys) if sum(a != b for a,b in zip(keys[0], k)) == 1
                   and keys[0][dim] != k[dim])
        left, right = keys[0], keys[pos]
        project = lambda k: k[:dim] + k[dim+1:]
        assert project(left) == project(right)
        assert mapped[left] != mapped[right]
    inconsistent = [(*keys[0], 0, 0), (*keys[0], 1, 0)]
    assert lookup(inconsistent, True)[0] != lookup(inconsistent, False)[0]

    # Same fixed snapshot and identical existing implementations, different cache flag.
    inputs = rows * 200
    baseline, cached = [lookup(inputs, flag) for flag in (False, True)]
    assert baseline[0] == cached[0]
    elapsed = {False: [], True: []}
    peaks = {}
    for n in range(21):
        for flag in (bool(n % 2), not n % 2):
            start = time.perf_counter_ns()
            output, _ = lookup(inputs, flag)
            elapsed[flag].append((time.perf_counter_ns() - start) / 1e6)
            assert output == baseline[0]
    for flag in (False, True):
        tracemalloc.start()
        lookup(inputs, flag)
        peaks[flag] = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
    return {'keys': 16, 'independent_requests': 48, 'omitted_dimension_counterexamples': 4,
            'inconsistent_key_counterexamples': 1, 'performance_rows': len(inputs),
            'median_ms': [statistics.median(elapsed[f]) for f in (False, True)],
            'tracked_python_peak_bytes': [peaks[f] for f in (False, True)],
            'process_shared_rss_kib': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            'modeled_bytes': [baseline[1], cached[1]]}


print(json.dumps(check(), indent=2))
