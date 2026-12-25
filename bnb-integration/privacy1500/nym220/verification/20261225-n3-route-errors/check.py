"""Check deterministic route-label error budgets in a closed synthetic roster."""
from itertools import product
from fractions import Fraction
import json


def analytic(p, d, u, ep, ed):
    return max(0, p - ep), p + min(d, ed) + u


def run():
    fixtures = enumerated = 0
    for p, d, u in product(range(4), repeat=3):
        size = p+d+u
        if size > 8:
            continue
        for ep, ed in product(range(p+2), range(d+2)):
            actual = set()
            for labels in product((False, True), repeat=size):
                enumerated += 1
                if p - sum(labels[:p]) <= ep and sum(labels[p:p+d]) <= ed:
                    actual.add(sum(labels))
            lo, hi = analytic(p,d,u,ep,ed)
            assert actual == set(range(lo,hi+1)), (p,d,u,ep,ed)
            fixtures += 1
    a = [str(Fraction(k, 12)) for k in analytic(7,1,4,0,0)]
    b = [str(Fraction(k, 12)) for k in analytic(7,1,4,1,1)]
    assert a == ["7/12","11/12"] and b == ["1/2","1"]
    return {"groups_and_budgets": fixtures, "latent_assignments": enumerated,
            "perfect_labels": a, "one_wrong_of_each": b}


if __name__ == "__main__":
    print(json.dumps(run(),indent=2))
