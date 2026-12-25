import itertools
for r,a,u in itertools.product([False,True],repeat=3):
 p=r and a and u
 assert p==(r==True and a==True and u==True)
 assert r or not p
 assert a or not p
 assert u or not p
for a,b in itertools.product([False,True],repeat=2):
 assert (a or b)==(b or a)
 assert (a or a)==a
print("8 Boolean triples and 4 Boolean pairs passed; six Lean statements NOT compiled")
