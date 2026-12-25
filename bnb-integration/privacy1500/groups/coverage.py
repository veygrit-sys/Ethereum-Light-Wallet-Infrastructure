"""L4. One row per audited flow, including unresolved flows."""
from itertools import product
from fractions import Fraction
def bounds(m,c,u):
 if any(type(x)!=int or x<0 for x in (m,c,u)):raise ValueError
 n=m+c+u
 return (Fraction(m,n),Fraction(m+u,n)) if n else None
if __name__=='__main__':
 for n in range(1,9):
  for m in range(n+1):
   for c in range(n-m+1):
    u=n-m-c
    outcomes=[Fraction(m+sum(v),n) for v in product([0,1],repeat=u)]
    assert bounds(m,c,u)==(min(outcomes),max(outcomes))
 assert bounds(0,0,0) is None
 print('164 nonempty count triples + empty case passed; no real route observed')
