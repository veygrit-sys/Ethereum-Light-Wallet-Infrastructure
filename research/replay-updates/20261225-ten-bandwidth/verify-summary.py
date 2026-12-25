"""Independent integrity and exact arithmetic check of the saved Round 5 CSV."""
from csv import reader
from fractions import Fraction
from itertools import combinations
import json


def read(path):
    with open(path, newline="") as handle:
        return [tuple(map(int, row)) for row in reader(handle)]


def p95(values):
    return sorted(values)[(len(values) * 95 + 99) // 100 - 1]


complete = {h: (new, old) for h, new, old in read("full.csv")}
pairs = read("pairs.csv")
assert len(complete) == 88
assert len(pairs) == len(set((a, b) for a, b, _, _, _ in pairs)) == 3828
assert sorted((a, b) for a, b, _, _, _ in pairs) == list(combinations(sorted(complete), 2))
neighbors = set(zip(sorted(complete), sorted(complete)[1:]))
assert all(full == complete[b][0] and 0 < delta < full and bool(next_) == ((a, b) in neighbors)
           for a, b, full, delta, next_ in pairs)

summary = {}
for name, group in (
    ("all", pairs),
    ("near", [row for row in pairs if row[1] - row[0] <= 10]),
    ("distant", [row for row in pairs if row[1] - row[0] >= 100000]),
):
    baseline = [row[2] for row in group]
    revised = [row[3] for row in group]
    drop = Fraction(100 * (sum(baseline) - sum(revised)), sum(baseline))
    summary[name] = {
        "pairs": len(group), "saving_pct": round(float(drop), 2),
        "baseline_p95_ms_10Mbps": round(float(5 + Fraction(p95(baseline), 1250)), 3),
        "revised_p95_ms_10Mbps": round(float(5 + Fraction(p95(revised), 1250)), 3),
    }

assert summary["all"]["saving_pct"] == 3.92 and summary["near"]["saving_pct"] == 40.38
print(json.dumps(summary, indent=2))
