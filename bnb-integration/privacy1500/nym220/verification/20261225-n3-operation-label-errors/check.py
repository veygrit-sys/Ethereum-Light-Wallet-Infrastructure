"""Compose existing route-label errors and operation coverage on finite data."""
from itertools import product
import json


def interval(ops, false_protected, false_direct):
    # An entirely protected operation can be spoiled by one mistaken P label.
    clean = sum(all(label == "P" for label in op) for op in ops)
    low = clean - min(clean, false_protected)
    remaining = false_direct
    high = 0
    for cost in sorted(op.count("D") for op in ops):
        if cost > remaining:
            break
        remaining -= cost
        high += 1
    return low, high


def completions(ops, false_protected, false_direct):
    labels = [label for op in ops for label in op]
    possible = set()
    visits = 0
    for truth in product(("P", "D"), repeat=len(labels)):
        if sum(a == "P" and b == "D" for a, b in zip(labels, truth)) > false_protected:
            continue
        if sum(a == "D" and b == "P" for a, b in zip(labels, truth)) > false_direct:
            continue
        i = 0
        count = 0
        for op in ops:
            count += all(x == "P" for x in truth[i:i+len(op)])
            i += len(op)
        possible.add(count)
        visits += 1
    return possible, visits


def main():
    conditions = visits = 0
    for sizes in ((1,), (1, 1), (1, 2), (2, 2), (1, 2, 2)):
        for labels in product("PDU", repeat=sum(sizes)):
            offsets = [sum(sizes[:i]) for i in range(len(sizes) + 1)]
            ops = tuple(labels[l:r] for l, r in zip(offsets, offsets[1:]))
            for ep, ed in product(range(labels.count("P") + 1), range(labels.count("D") + 1)):
                lower, upper = interval(ops, ep, ed)
                possible, count = completions(ops, ep, ed)
                assert possible == set(range(lower, upper + 1)), (ops, ep, ed, possible)
                conditions += 1
                visits += count
    # A label histogram does not determine the cost distribution per operation.
    spread = (("P", "D"), ("P", "D"))
    concentrated = (("P", "P"), ("D", "D"))
    assert interval(spread, 0, 1) == (0, 1)
    assert interval(concentrated, 0, 1) == (1, 1)
    print(json.dumps({
        "conditions": conditions, "admissible_completions": visits,
        "counterexample": {"spread": [0, 1], "concentrated": [1, 1]},
    }, indent=2))


if __name__ == "__main__":
    main()
