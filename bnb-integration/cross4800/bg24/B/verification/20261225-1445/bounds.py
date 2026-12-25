"""Exact bounds with separately certified minima on missing route classes."""
from fractions import Fraction


def bounds(protected, direct, unknown, cap, min_protected, min_direct):
    counts = protected, direct, unknown, cap, min_protected, min_direct
    if any(type(v) is not int or v < 0 for v in counts):
        raise ValueError('expected nonnegative integer counts')
    if min_protected + min_direct > cap:
        return 'inconsistent', None
    total = protected + direct + unknown + cap
    if not total:
        return 'empty', None
    return 'identified_interval', (
        Fraction(protected + min_protected, total),
        1 - Fraction(direct + min_direct, total),
    )
