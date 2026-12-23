"""Exact finite toy observer model; not a network or wallet privacy theorem."""
from fractions import Fraction as F
from itertools import product

def distribution(p, n, mode):
    out = {}
    for hits in product((0, 1), repeat=n):
        w = F(1)
        for h in hits:
            w *= p if h else 1-p
        if mode == "bare":
            key = hits
        elif mode == "flags":
            key = (1,) * n
        elif mode == "sizes":
            key = (tuple([1]*n), tuple(32 if h else 16 for h in hits))
        elif mode == "matched":
            key = (tuple([1]*n), (32,)*n)
        else:
            raise ValueError(mode)
        out[key] = out.get(key, F(0)) + w
    assert sum(out.values()) == 1
    return out

def tv(a, b):
    return sum((abs(a.get(k, 0)-b.get(k, 0)) for k in a.keys() | b.keys()), F(0))/2

def run():
    count = 0
    for n in range(1, 7):
        for p, q in product((F(0), F(1, 4), F(1, 2), F(1)), repeat=2):
            bare = tv(distribution(p,n,"bare"),distribution(q,n,"bare"))
            assert tv(distribution(p,n,"flags"),distribution(q,n,"flags")) == 0
            assert tv(distribution(p,n,"sizes"),distribution(q,n,"sizes")) == bare
            assert tv(distribution(p,n,"matched"),distribution(q,n,"matched")) == 0
            assert F(0) <= bare <= F(1)
            count += 1
    assert tv(distribution(F(0),1,"sizes"),distribution(F(1),1,"sizes")) == 1
    return {"exact_parameter_pairs":count,"one_slot":{"flag_tv":"0","unequal_size_tv":"1","matched_size_tv":"0","dummy_padding_bytes":16},"scope":"finite iid toy traces; no transport guarantee"}
