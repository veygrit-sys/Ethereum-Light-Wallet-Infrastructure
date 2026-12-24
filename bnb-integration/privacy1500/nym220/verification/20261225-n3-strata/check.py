from fractions import Fraction
from itertools import product
import json


def predicted(groups, global_cap):
    denominator = sum(p + d + u for p, d, u, _ in groups)
    denominator += min(global_cap, sum(cap for _, _, _, cap in groups))
    if denominator == 0:
        return None
    return (
        Fraction(sum(p for p, _, _, _ in groups), denominator),
        1 - Fraction(sum(d for _, d, _, _ in groups), denominator),
    )


def enumerate_completions(groups, global_cap):
    choices = [
        [
            (k, p + protected_unknown + protected_missing, p + d + u + k)
            for k in range(cap + 1)
            for protected_unknown in range(u + 1)
            for protected_missing in range(k + 1)
        ]
        for p, d, u, cap in groups
    ]
    ratios = set()
    tested = 0
    for completion in product(*choices):
        if sum(k for k, _, _ in completion) > global_cap:
            continue
        tested += 1
        denominator = sum(n for _, _, n in completion)
        if denominator:
            ratios.add(Fraction(sum(p for _, p, _ in completion), denominator))
    return (min(ratios), max(ratios)) if ratios else None, tested


def main():
    small = list(product(range(2), range(2), range(2), range(3)))
    cases = completions = 0
    for groups in product(small, repeat=2):
        for global_cap in range(6):
            exact, tested = enumerate_completions(groups, global_cap)
            assert predicted(groups, global_cap) == exact, (groups, global_cap)
            cases += 1
            completions += tested

    sample = ((3, 1, 1, 1), (4, 0, 1, 3))
    for global_cap, expected in (
        (0, (Fraction(7, 10), Fraction(9, 10))),
        (2, (Fraction(7, 12), Fraction(11, 12))),
        (8, (Fraction(1, 2), Fraction(13, 14))),
    ):
        exact, tested = enumerate_completions(sample, global_cap)
        assert predicted(sample, global_cap) == exact == expected
        cases += 1
        completions += tested
    assert predicted((), 0) is None
    print(json.dumps({"cases": cases, "completion_counts": completions}, indent=2))


if __name__ == "__main__":
    main()
