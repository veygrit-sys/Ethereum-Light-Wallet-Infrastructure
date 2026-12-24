"""Offline P-frame length replay for two archived targets and caches from A.

Only the cache subsets are held out. The query and headers are reused. The
observer sees one response length. Padding and one possible full retry are
cost calculations, not measured network traffic or a privacy guarantee.
"""
from random import Random
from statistics import median


_WIDTHS = (8, 16, 32, 48)
_FIT_WIDTH = 32
_SEED = 20261224


def _two_bins(lengths):
    """Try every distinct cut, rounding each group up to its largest frame."""
    ordered = sorted(lengths)
    n = len(ordered)
    cap = ordered[-1]
    costs = (
        (j * size + (n - j) * cap, size)
        for j, size in enumerate(ordered[:-1], 1)
        if size < ordered[j]
    )
    total, small = min(costs)
    return (small, cap), total


def _apply(lengths, ceilings, fresh):
    small, large = ceilings
    returned = [small if v <= small else max(large, v) for v in lengths]
    n = len(lengths)
    mean = sum(returned) / n
    return {
        "cases": n,
        "minimum": min(lengths),
        "maximum": max(lengths),
        "raw_mean": sum(lengths) / n,
        "n_small": sum(v <= small for v in lengths),
        "n_large": sum(small < v <= large for v in lengths),
        "overflow": sum(v > large for v in lengths),  # Sent at raw length.
        "length_count": len(set(returned)),
        "rounded_mean": mean,
        "extra_B": (sum(returned) - sum(lengths)) / n,
        "cheaper_at_half": sum(2 * v < fresh for v in returned),
        "break_even_p_pct": 100 * (1 - mean / fresh),
        "half": mean + fresh / 2,
    }


def check_sizes(proof, rows, targets, expected_cases=None):
    """Use the caller's verified specialist module and immutable observations."""
    if len(rows) != 2 or len(targets) != 2:
        raise ValueError("expected two observations and their corresponding views")
    panel = targets[0].panel
    size = len(panel)
    if size != 64 or len({address for address, _ in panel}) != size:
        raise ValueError("expected 64 distinct addresses")
    if targets[0].root == targets[1].root:
        raise ValueError("expected different target roots")

    full = []
    reference = []
    for row, target in zip(rows, targets):
        accounts = row["accounts"][:size]
        if (target.panel != panel or proof.panel_of(accounts) != panel
                or target.root != proof.binary(row["header"]["stateRoot"], 32)):
            raise ValueError("target root or ordered query mismatch")
        expected = proof.reference(accounts)
        frame = proof.packet(target, [])
        fresh = proof.decode(frame, target.root, panel, {})
        if fresh != expected or target.answers != expected:
            raise ValueError("full response differs from archived account or slot bytes")
        reference.append(expected)
        full.append(len(frame))

    observed = {}

    def replay(indices, output, design):
        base = proof.View(rows[0], indices)
        for i, target in enumerate(targets):
            frame = proof.packet(target, [base])
            decoded = proof.decode(frame, target.root, panel, base.cache)
            if decoded != reference[i]:
                raise ValueError(f"decoded bytes differ at target {i}, subset {indices}")
            if expected_cases is not None:
                key = (design, 'AB'[i], len(indices), len(output[i]))
                observed[key] = len(frame)
            output[i].append(len(frame))

    circular = {}
    seen = set()
    for width in _WIDTHS:
        lengths = ([], [])
        for start in range(size):
            indices = tuple((start + j) % size for j in range(width))
            seen.add(frozenset(indices))
            replay(indices, lengths, "circular")
        circular[width] = lengths
    if len(seen) != size * len(_WIDTHS):
        raise ValueError("repeated circular subset")

    # Freeze the thresholds using only the 32-address windows at A.
    train = circular[_FIT_WIDTH][0]
    ceilings, optimal_total = _two_bins(train)
    fitted = _apply(train, ceilings, full[0])
    if fitted["overflow"] or fitted["rounded_mean"] * len(train) != optimal_total:
        raise ValueError("two-bin allocation disagrees with the fitted cost")

    held_out = ([], [])
    rng = Random(_SEED)
    for _ in range(size):
        indices = tuple(sorted(rng.sample(range(size), _FIT_WIDTH)))
        subset = frozenset(indices)
        if subset in seen:
            raise ValueError("held-out subset overlaps a circular or earlier test subset")
        seen.add(subset)
        replay(indices, held_out, "held_out")

    if expected_cases is not None:
        for key, length in observed.items():
            if expected_cases.get(key) != length:
                raise ValueError(f"paper cache row mismatch {key}: decoded {length} bytes")
        if len(observed) != len(expected_cases):
            raise ValueError("unexpected paper cache rows")
    summary = []
    for i, fresh in enumerate(full):
        for width, pair in circular.items():
            values = pair[i]
            summary.append({
                "block": i, "n": width, "minimum": min(values),
                "median": median(values), "maximum": max(values),
                "mean": sum(values) / len(values),
                "cheaper_at_half": sum(2 * v < fresh for v in values),
                "distinct_byte_sizes": len(set(values)),
            })
    return {
        "fresh_B": full,
        "fields_per_target": [len(result) for result in reference],
        "circular_decodes": sum(len(v) for pair in circular.values() for v in pair),
        "held_out_decodes": sum(map(len, held_out)),
        "held_out_seed": _SEED,
        "summary": summary,
        "two_bins_B": list(ceilings),
        "fit": fitted,
        "transfer": [dict(block=i, **_apply(v, ceilings, full[i]))
                     for i, v in enumerate(held_out)],
    }
