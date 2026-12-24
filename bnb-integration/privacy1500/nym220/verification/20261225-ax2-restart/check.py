"""Simulate crashes at each instruction boundary of a mock publication."""
from itertools import product
import json


def one_publication(mode, schedule):
    durable = False
    published = 0

    def apply():
        nonlocal durable, published
        if mode == "atomic":
            if not durable:
                durable, published = True, published + 1
        else:
            raise AssertionError(mode)

    def mark():
        nonlocal durable
        durable = True

    def show():
        nonlocal published
        published += 1

    actions = {
        "atomic": (lambda: None, apply),
        "mark_first": (mark, show),
        "show_first": (show, mark),
    }[mode]
    for cut in (*schedule, len(actions)):
        # Recover the durable key, never the interrupted instruction pointer.
        if durable:
            continue
        for action in actions[:cut]:
            action()
    return published


def run():
    modes = ("atomic", "mark_first", "show_first")
    result = {}
    for mode in modes:
        failures = {"lost": 0, "duplicate": 0, "once": 0}
        schedules = tuple(product(range(3), repeat=4))
        for cuts in schedules:
            total = one_publication(mode, cuts)
            state = "lost" if total == 0 else "once" if total == 1 else "duplicate"
            failures[state] += 1
        result[mode] = {"schedules": len(schedules), **failures}
    assert result["atomic"] == {"schedules": 81, "lost": 0, "duplicate": 0, "once": 81}
    assert result["mark_first"] == {"schedules": 81, "lost": 40, "duplicate": 0, "once": 41}
    assert result["show_first"] == {"schedules": 81, "lost": 0, "duplicate": 40, "once": 41}
    return result


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
