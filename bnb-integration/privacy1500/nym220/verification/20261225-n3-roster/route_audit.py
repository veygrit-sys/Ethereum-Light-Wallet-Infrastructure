"""Reconcile classifications with an independent roster of dispatched attempts."""

from collections import Counter
from fractions import Fraction
from typing import NamedTuple


class Counts(NamedTuple):
    protected: int
    direct: int
    unknown: int


def reconcile(roster, evidence):
    """Reject duplicate or unmatched identifiers. Retain missing rows as unknown."""
    roster_ids = set()
    for attempt_id in roster:
        if attempt_id in roster_ids:
            raise ValueError("duplicate roster ID")
        roster_ids.add(attempt_id)

    seen_ids = set()
    tally = Counter()
    for attempt_id, route in evidence:
        if attempt_id not in roster_ids:
            raise ValueError("evidence ID absent from roster")
        if attempt_id in seen_ids:
            raise ValueError("duplicate evidence ID")
        if route not in {"protected", "direct", "unknown"}:
            raise ValueError("invalid route classification")
        seen_ids.add(attempt_id)
        tally[route] += 1
    missing = len(roster_ids) - len(seen_ids)
    return Counts(tally["protected"], tally["direct"], tally["unknown"] + missing)


def bounds(counts, *, max_unlisted):
    """Return exact endpoints. Pass None when no population cap is established."""
    if any(type(count) is not int or count < 0 for count in counts):
        raise ValueError("invalid route count")
    if max_unlisted is None:
        return None
    if type(max_unlisted) is not int or max_unlisted < 0:
        raise ValueError("invalid population cap")
    capacity = sum(counts) + max_unlisted
    if capacity == 0:
        return None
    return (
        Fraction(counts.protected, capacity),
        Fraction(capacity - counts.direct, capacity),
    )
