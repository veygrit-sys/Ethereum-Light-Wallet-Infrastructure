from fractions import Fraction
from itertools import product
import json
from bounds import bounds

checked = vectors = contradictions = empty = 0
for p,d,u,cap,a,b in product(range(4),range(4),range(4),range(5),range(4),range(4)):
    status, got = bounds(p,d,u,cap,a,b)
    candidates = []
    for k in range(cap+1):
        for missing_protected in range(k+1):
            if missing_protected < a or k-missing_protected < b:
                continue
            if p+d+u+k:
                candidates.extend(Fraction(p+t+missing_protected,p+d+u+k) for t in range(u+1))
    if candidates:
        assert status == 'identified_interval'
        assert got == (min(candidates), max(candidates))
        vectors += len(candidates)
    elif a+b>cap:
        assert status == 'inconsistent'
        contradictions += 1
    else:
        assert status == 'empty'
        empty += 1
    checked += 1
print(json.dumps(dict(cases=checked, completions=vectors,inconsistent=contradictions,empty=empty)))
