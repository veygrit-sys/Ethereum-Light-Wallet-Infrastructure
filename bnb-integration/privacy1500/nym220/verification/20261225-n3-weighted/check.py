"""Synthetic weighted variant of fixed-roster coverage."""
from collections import deque
from fractions import Fraction
from itertools import product
import json
from statistics import median
from time import perf_counter_ns
import tracemalloc


def certain_loss_assignment(weights, slots):
    eligible = {operation: [] for operation in weights}
    for slot, permitted in enumerate(slots):
        for operation in permitted & weights.keys():
            eligible[operation].append(slot)
    by_slot, by_operation = {}, {}
    for root in sorted(weights, key=lambda op: (-weights[op], op)):
        parents = {}
        reached = {root}
        queue = deque([root])
        while queue:
            operation = queue.popleft()
            for slot in eligible[operation]:
                if slot in parents:
                    continue
                parents[slot] = operation
                if slot not in by_slot:
                    while slot is not None:
                        operation = parents[slot]
                        previous = by_operation.get(operation)
                        by_operation[operation] = slot
                        by_slot[slot] = operation
                        slot = previous
                    queue.clear()
                    break
                next_operation = by_slot[slot]
                if next_operation not in reached:
                    reached.add(next_operation)
                    queue.append(next_operation)
    assert len(by_slot) == len(by_operation)
    assert all(op in slots[slot] for op, slot in by_operation.items())
    return by_operation


def bounds(clean, unknown, direct, slots):
    keys = set(clean) | set(unknown) | set(direct)
    if len(keys) != len(clean) + len(unknown) + len(direct):
        raise ValueError("inconsistent preclassified roster")
    if any(type(w) is not int or w < 0 for group in (clean, unknown, direct) for w in group.values()):
        raise ValueError("weights must be nonnegative integers")
    if any(not permitted <= keys for permitted in slots):
        raise ValueError("operation is outside the roster")
    total = sum(sum(group.values()) for group in (clean, unknown, direct))
    if total == 0:
        return None
    lost = sum(clean[op] for op in certain_loss_assignment(clean, slots))
    weight_a = sum(clean.values())
    return Fraction(weight_a - lost, total), Fraction(weight_a + sum(unknown.values()), total)


def enumerated_loss(weights, slots):
    maximum, count = 0, 0
    for assignment in product(*[(None, *opts) for opts in slots]):
        count += 1
        loss = sum(weights.get(op, 0) for op in set(assignment))
        maximum = max(maximum, loss)
    return maximum, count


def verify():
    operations = range(3)
    subsets = [{op for op in operations if bits & (1 << op)} for bits in range(8)]
    cases = assignments = 0
    for slots in product(subsets, repeat=3):
        for weights in (dict(zip(operations, w)) for w in product((0, 1, 4), repeat=3)):
            lost, count = enumerated_loss(weights, slots)
            assert lost == sum(weights[op] for op in certain_loss_assignment(weights, slots))
            cases += 1
            assignments += count
    assert bounds({0: 5, 1: 1}, {2: 2}, {3: 2}, [{0, 1}]) == (Fraction(1, 10), Fraction(4, 5))
    assert certain_loss_assignment({0: 9, 1: 4}, [{0, 1}, {0}]) == {0: 1, 1: 0}
    assert bounds({0: 0}, {}, {}, [{0}]) is None
    return cases, assignments


def benchmark():
    weights = {i: i + 1 for i in range(10)}
    slots = [{i, i + 1, i + 2} for i in range(8)]
    expected, assignments = enumerated_loss(weights, slots)
    methods = {
        "enumeration": lambda: enumerated_loss(weights, slots)[0],
        "ordered_matching": lambda: sum(weights[op] for op in certain_loss_assignment(weights, slots)),
    }
    result = {"operations": len(weights), "slots": len(slots), "assignments": assignments, "runs": 9}
    for name, run in methods.items():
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
        result[name] = {"median_ns": median(times), "peak_traced_bytes": peak}
    return result


if __name__ == "__main__":
    cases, assignments = verify()
    print(json.dumps({"cases": cases, "assignments": assignments, "benchmark": benchmark()}, indent=2))
