"""Exact synthetic byte accounting for BG24-B02."""
from fractions import Fraction
from itertools import product
import json


def counted_costs(requests, baseline_attempts, candidate_attempts, setup):
    fixed = sum(256 for _ in requests)
    baseline = fixed + sum(len(bytes(1024)) for _ in baseline_attempts)
    candidate = fixed + sum(len(bytes(1024)) for _ in candidate_attempts) + len(bytes(setup))
    return baseline, candidate


def main():
    checked = 0
    for n, baseline, candidate, setup in product(range(1, 11), range(1, 13), range(13), (0, 1, 128, 256, 512, 1024)):
        before, after = counted_costs(range(n), range(baseline), range(candidate), setup)
        by_fraction = Fraction(before - after, before) >= Fraction(3, 10)
        by_integer = 768 * n + 10240 * candidate + 10 * setup <= 7168 * baseline
        assert by_fraction == by_integer
        checked += 1
    without_retry = counted_costs(range(8), range(8), range(5), 0)
    with_retry = counted_costs(range(8), range(8), range(6), 0)
    with_setup = counted_costs(range(8), range(8), range(5), 1)
    assert Fraction(without_retry[0] - without_retry[1], without_retry[0]) == Fraction(3, 10)
    assert all(Fraction(a - b, a) < Fraction(3, 10) for a, b in (with_retry, with_setup))
    print(json.dumps({"synthetic_cases": checked, "byte_pairs": {"threshold": without_retry, "one_extra_attempt": with_retry, "one_setup_byte": with_setup}}, indent=2))


if __name__ == "__main__":
    main()
