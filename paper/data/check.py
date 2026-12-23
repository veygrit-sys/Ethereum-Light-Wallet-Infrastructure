"""Recalculate the study's descriptive results from the enclosed CSV tables."""
import csv
import hashlib
import math
from collections import defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent


def require(test, label):
    if not test:
        raise ValueError(label)


def integrity():
    lines = (ROOT / "SHA256SUMS").read_text(encoding="ascii").splitlines()
    expected = {"cache.csv", "restart.csv", "million.csv", "w10.csv", "README.md", "check.py"}
    for record in lines:
        digest, name = record.split("  ")
        require(name in expected, "Unexpected manifest entry")
        expected.remove(name)
        require(hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, name)
    require(not expected, "Incomplete manifest")


def rows(table):
    with (ROOT / (table + ".csv")).open(encoding="utf-8", newline="") as stream:
        for record in csv.DictReader(stream):
            yield {k: int(v) if v.isdigit() else v for k, v in record.items()}


def partition(lengths):
    """Minimum total for every exact group count, with ceilings at observed sizes."""
    values = sorted(lengths)
    n = len(values)
    # For each prefix length, keep (total bytes, ordered ceilings).
    prev = {0: (0, ())}
    for k in range(1, n + 1):
        cur = {}
        for end in range(k, n + 1):
            ceiling = values[end - 1]
            cur[end] = min((cost + (end - start) * ceiling, bins + (ceiling,))
                           for start, (cost, bins) in prev.items() if start < end)
        yield k, cur[n]
        prev = cur


def cache():
    groups = defaultdict(dict)
    for r in rows("cache"):
        key = r["design"], r["target"], r["cached_accounts"]
        idx = r["subset_id"]
        require(idx not in groups[key] and r["full_B"] == 191843, "Cache key or reference")
        groups[key][idx] = r
    expected = {("circular", t, w) for t in "AB" for w in (8, 16, 32, 48)}
    expected.update(("held_out", t, 32) for t in "AB")
    require(groups.keys() == expected, "Cache groups")
    for sample in groups.values():
        require(sorted(sample) == list(range(64)), "Cache indices")
    fit = groups["circular", "A", 32]
    full = fit[0]["full_B"]
    x = [v["raw_B"] for v in fit.values()]
    require(len(set(x)) == 64, "Fit lengths")
    results = dict(partition(x))
    caps = results[2][1]
    require(caps == (86339, 98819), "Fitted ceilings")
    print("Circular A, 32 cached accounts. Optimal mean by ceiling count")
    print(" k     mean_B    extra_B    p_star    cheaper/64")
    for k, ref in [(1, 6324416), (2, 5962496), (4, 5920848), (8, 5893138), (64, 5873803)]:
        total, levels = results[k]
        padded = [min(q for q in levels if q >= b) for b in x]
        require(total == sum(padded) == ref, "Minimum at k=" + str(k))
        print(f"{k:2d} {total/64:10.2f} {(total-sum(x))/64:10.2f} "
              f"{1-total/(64*full):9.2%} {sum(2*c < full for c in padded):8d}")
    print("Fixed ceilings (B)", *caps)
    print("Sample / target / cached / mode     min      p50      max      mean      p_star"
          "     C(0.5)-F   wins  overflow  distinct")
    for design, target, width in sorted(groups):
        group = list(groups[design, target, width].values())
        for r in group:
            b = r["raw_B"]
            applied = next((q for q in caps if q >= b), b)
            want = (applied, int(b > caps[-1])) if width == 32 else ("", "")
            require((r["padded_B"], r["overflow"]) == want, "Padding rule")
        for label in (["raw", "padded"] if width == 32 else ["raw"]):
            y = [r[label + "_B"] for r in group]
            mean = sum(y) / 64
            wins = sum(2*b < full for b in y)
            count = sum(r["overflow"] for r in group) if label == "padded" else "-"
            print(f"{design} {target} {width:2d} {label:6s} {min(y):11d} {median(y):9.1f}"
                  f" {max(y):8d} {mean:10.2f} {1-mean/full:9.2%} {mean-full/2:+11.2f}"
                  f" {wins:6d} {str(count):9s} {len(set(y)):6d}")
            if width == 32 and label == "padded":
                profile = (y.count(caps[0]), y.count(caps[1]), count)
                expected_profile = {("circular", "A"): (29, 35, 0), ("circular", "B"): (0, 0, 64),
                                    ("held_out", "A"): (2, 61, 1), ("held_out", "B"): (0, 0, 64)}
                require(profile == expected_profile[design, target], "Ceiling allocation")
                print("  small / large / overflow", *profile)
            if width == 32:
                ref = {("circular", "A"): (34, 29), ("circular", "B"): (0, 0),
                       ("held_out", "A"): (52, 2), ("held_out", "B"): (0, 0)}
                require(wins == ref[design, target][int(label == "padded")], "Win count")


def restart():
    pairs = sorted(rows("restart"), key=lambda row: row["pair"])
    require([r["pair"] for r in pairs] == list(range(88)), "Restart indices")
    require(len({r["cache_height"] for r in pairs}) == 88, "Cache height count")
    require({(r["shared_B"], r["fresh_B"]) for r in pairs} == {(25346, 28142)}, "Bodies")
    diffs = [r["shared_readUs"] - r["fresh_readUs"] for r in pairs]
    data = sorted(diffs)
    faster = sum(d < 0 for d in data)
    saved = pairs[0]["fresh_B"] - pairs[0]["shared_B"]
    require((data[43], faster) == (3506, 19), "Paired read time")
    print(f"Restart, shared minus fresh. Rank 44 of 88 = {data[43]/1000:.3f} ms,"
          f" {faster}/88 faster, {saved} B saved")
    for arm in ("shared", "fresh"):
        ordered = sorted(r[arm + "_readUs"] for r in pairs)
        print(f"  {arm} p50 {ordered[43]/1000:.3f} ms, p95 {ordered[83]/1000:.3f} ms")
    require(sum(r["first"] == "shared" for r in pairs) == 44, "Restart order balance")


def risk():
    series = list(rows("w10"))
    full = [t["full_B"] for t in series]
    budget = sum(full)
    base = sum(t["common_B"] for t in series)
    require((len(set(t["height"] for t in series)), base, budget) == (9, 161007, 253395), "W10")
    outcomes = {}
    for n in range(10):
        costs = [base + sum(charges) for charges in combinations(full, n)]
        require(all((cost > budget) == (n >= 4) for cost in costs), "Retry boundary")
        outcomes[n] = costs
    require(sum(map(len, outcomes.values())) == 512, "Failure set count")
    print(f"W10, all 512 subsets. Max at 3 = {max(outcomes[3])} B < {budget} B"
          f" < {min(outcomes[4])} B = min at 4")
    # Each law is uniform on subsets conditional on the number n of failures.
    lower = {0: Fraction(1, 4), 3: Fraction(3, 4)}
    iid = {n: Fraction(math.comb(9, n)*3**(9-n), 4**9) for n in outcomes}
    upper = {1: Fraction(5, 12), 2: Fraction(1, 4), 4: Fraction(1, 3)}
    for label, pmf in [("lower", lower), ("iid", iid), ("upper", upper)]:
        require(sum(pmf.values()) == 1, label)
        require(sum(n*p for n, p in pmf.items()) == Fraction(9, 4), label)
        require(sum(n*(n-1)*p for n, p in pmf.items()) == Fraction(72, 16), label)
        mean = sum(p*sum(outcomes[n])/len(outcomes[n]) for n, p in pmf.items())
        tail = sum(p for n, p in pmf.items() if n >= 4)
        print(f"  {label:6s} mean {float(mean):.2f} B, excess probability {tail} ({float(tail):.2%})")


def million():
    seen = set()
    for r in rows("million"):
        key = r["order"], r["queries"]
        require(key not in seen and r["accounts"] == 1000000, "Synthetic key")
        seen.add(key)
        require(r["queries"] == r["verified"], "Recorded verification count")
        repeated = r["repeated_zlib_B"]
        unique = r["unique_zlib_B"]
        saving = 100*(1 - unique/repeated)
        require(f"{saving:.6f}" == r["saved_pct"], "Synthetic percentage")
        if r["queries"] == 1000000:
            print(f"Synthetic 1M, {r['order']}: {repeated} B -> {unique} B, saved {saving:.6f}%")
    require(seen == {(o, n) for o in ("address", "trie_key") for n in (1, 6, 64, 1000, 1000000)},
            "Synthetic coverage")


if __name__ == "__main__":
    integrity()
    cache()
    restart()
    risk()
    million()
    print("PASS - archived table arithmetic only")
