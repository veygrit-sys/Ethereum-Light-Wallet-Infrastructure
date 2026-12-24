from fractions import Fraction as F
from itertools import product
def coverage(m,c,u,limit):
 if any(type(t)!=int or t<0 for t in (m,c,u)): raise ValueError
 if limit is None:return 'unknown-bound'
 if type(limit)!=int or limit<0: raise ValueError
 n=m+c+u+limit
 if not n:return 'empty'
 return F(m,n),F(n-c,n)
if __name__=='__main__':
 cases=0
 for m,c,u,k in product(range(5),repeat=4):
  z=[F(m+a,m+c+u+j) for j in range(k+1) if m+c+u+j for a in range(u+j+1)]
  assert coverage(m,c,u,k)==((min(z),max(z)) if z else 'empty')
  cases+=1
 assert coverage(7,1,2,None)=='unknown-bound'
 print(cases,coverage(7,1,2,0),coverage(7,1,2,2))
