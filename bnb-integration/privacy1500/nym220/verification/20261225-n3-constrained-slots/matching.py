"""Offline bounds for preclassified operations and independently capped slots."""

from collections import deque


def matching_certificate(eligible):
    """Return a matching and a vertex cover of equal cardinality."""
    left = {}
    right = {}
    for start in range(len(eligible)):
        parent = {}
        seen = {start}
        todo = deque([start])
        while todo:
            slot = todo.popleft()
            for operation in eligible[slot]:
                if operation in parent:
                    continue
                parent[operation] = slot
                if operation not in right:
                    while operation is not None:
                        s = parent[operation]
                        previous = left.get(s)
                        left[s] = operation
                        right[operation] = s
                        operation = previous
                    todo.clear()
                    break
                next_slot = right[operation]
                if next_slot not in seen:
                    seen.add(next_slot)
                    todo.append(next_slot)
    reached_left = set(range(len(eligible))) - left.keys()
    reached_right = set()
    todo = deque(reached_left)
    while todo:
        slot = todo.popleft()
        for operation in eligible[slot]:
            if left.get(slot) == operation or operation in reached_right:
                continue
            reached_right.add(operation)
            next_slot = right[operation]
            if next_slot not in reached_left:
                reached_left.add(next_slot)
                todo.append(next_slot)
    cover_left = left.keys() - reached_left
    return left, (cover_left, reached_right)


def bounds(clean, ambiguous, direct, slots):
    """Known operation sets are disjoint; all missing slots are optional."""
    if clean & ambiguous or ambiguous & direct or direct & clean:
        raise ValueError("operation categories intersect")
    roster = clean | ambiguous | direct
    if any(not options <= roster for options in slots):
        raise ValueError("slot includes an operation outside the fixed roster")
    eligible = [options & clean for options in slots]
    matching, (left, right) = matching_certificate(eligible)
    assert len(set(matching.values())) == len(matching)
    assert all(op in eligible[slot] for slot, op in matching.items())
    assert all(slot in left or op in right for slot, options in enumerate(eligible) for op in options)
    assert len(left) + len(right) == len(matching)
    return len(clean) - len(matching), len(clean) + len(ambiguous)
