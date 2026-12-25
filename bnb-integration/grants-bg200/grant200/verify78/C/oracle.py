"""Independent offline Python oracles. Never pass expected outputs into Node."""
from itertools import product, permutations
from fractions import Fraction
from decimal import Decimal
from pathlib import Path
import hashlib, json, subprocess, collections, sys, re
assert __debug__
checks=[]
def add(i, fixture, target):
    checks.append((f'C{i:02}',fixture,target))
def event(key,t,v,**fields):
    return dict(key=key,known=t,effective=1,value=v,**fields)
flags=[False,True]
for t,until,eligible,revoked in product(range(20,24),range(20,24),flags,flags):
    add(2,dict(t=t,until=until,eligible=eligible,revoked=revoked),eligible and not revoked and until>t)
identities=list(product([56,204],['asset1','asset2'],['v1','v2']))
def ident(x):return dict(chain=x[0],asset=x[1],version=x[2],symbol='Alias',variant='Asset' if x[1]=='asset1' else 'BEP20')
for a,b in product(identities,repeat=2):
    add(4,dict(scope=ident(a),record=ident(b)),a==b)
for now,known,priceAt in product(range(20,25),range(16,26),range(7,27)):
    add(5,dict(known=known,priceAt=priceAt,now=now),now-10<=priceAt<=known<=now)
U=2**256-1
for x,n,d in product([0,1,2**53+1,2**128-1,U],[0,1,17,10**18,U],[0,1,3,10**18,U]):
    y=Fraction(x*n,d) if d else None
    add(7,dict(units=str(x),numerator=str(n),denominator=str(d)),None if y is None else
        [str(int(y)),str(int((y-int(y))*d)),str(d)])
for order in permutations([event('a',2,'old'),event('a',5,'amend'),event('a',8,'new')]):
    for t in range(10):
        add(8,dict(rows=order,t=t),[x for x,k in [('old',2),('amend',5),('new',8)] if k<=t][-1:])
add(8,dict(rows=[event('a',2,1),event('a',2,2)],t=2),None)
for states in product(['observed','pending','removed'],repeat=3):
    rows=[dict(key=str(i),asset='T',state=s,units=str(10**i)) for i,s in enumerate(states)]
    add(9,rows,{s:str(sum(10**i for i,state in enumerate(states) if state==s)) for s in
                ('observed','pending','removed','fee','refund')})
permissions={'owner':7,'auditor':6,'user':4,'unknown':0}
record=dict(id='alias',amount='18',date=3,private='hidden')
def disclose(mask):return {k:v for i,(k,v) in enumerate(record.items()) if mask&(1<<i)}
for role,mask in permissions.items():
    for req in range(16):
        add(13,dict(role=role,record=record,fields=list(disclose(req))),disclose(mask&req))
r0=dict(pool='a',asset='T',at=3,units='7')
for copies in range(1,6):
    for x in [dict(r0,pool='b'),dict(r0,units='4'),dict(r0)]:
        rows=[r0]*copies+[x]
        for seq in [rows,rows[::-1]]:
            distinct={(r['pool'],r['units']) for r in seq}
            add(15,seq,None if len(distinct)>len({r['pool'] for r in seq}) else str(sum(int(v) for _,v in distinct)))
sources=[dict(numerator='0'),dict(numerator='4'),dict(priceAt=None),dict(numerator=None),dict(denominator=None)]
for ix in product(range(5),repeat=3):
    add(16,[sources[j] for j in ix],[['0','400',None,None,None][j] for j in ix])
for x in [-1,0,1,2**53-1,2**53,2**53+1,2**128,U-1,U,U+1]:
    add(17,str(x),format(x,'x') if 0<=x<=U else None)
for role,mask in permissions.items():
    for eligible in flags:
        add(1,dict(role=role,record=dict(**record,eligible=eligible)),disclose(mask))
for send,cancel in product([2,3,4],repeat=2):
    for rows in permutations([event('k',send,'send'),event('k',cancel,'cancel')]):
        for t in range(1,6):
            add(3,dict(rows=rows,t=t),'cancelled' if t>=cancel else 'observed' if t>=send else 'unseen')
quotes=[event('q',2,1,priceAt=2,validUntil=5,numerator='115',denominator='100'),
        event('q',6,2,priceAt=6,validUntil=9,numerator='137',denominator='100')]
for rows in permutations(quotes):
    for t,x in product(range(11),[0,19,130,2**53+1]):
        price={2:'1.15',3:'1.15',4:'1.15',6:'1.37',7:'1.37',8:'1.37'}.get(t)
        add(6,dict(quotes=rows,t=t,units=str(x)),[str(x),str(int(Decimal(price)*x))] if price else None)
for a,b in product([None,9,10,14,15,20,21],repeat=2):
    add(10,dict(rootAt=a,priceAt=b),a in range(15,21) and b in range(10,21))
rows=[event('pay',28,1,units='100',state='observed',asset='T'),event('refund',34,2,units='22',state='refund',asset='T')]
for seq in permutations(rows):
    for t,v in [(27,0),(28,100),(31,100),(32,100),(34,78),(59,78)]:
        add(11,dict(rows=seq,t=t),str(v))
for n in range(2,11):
    group=[dict(id=str(i),units=str(5*i+2)) for i in range(n)]
    for i,r in enumerate(group):
        add(12,dict(all=group,subset=group[:i]+group[i+1:]),[r['id'],r['units']])
    for subset in [group,group[2:]]:
        add(12,dict(all=group,subset=subset),None)
for ids in product(['a','b',None],repeat=3):
    rows=[dict(provider=i,root=r) for i,r in enumerate(ids)]
    add(14,rows,None if None in ids else int('a' in ids)+int('b' in ids))
rules=[event('x',1,'old'),event('y',1,'other'),event('x',5,'new')]
for at,region,code in product(range(8),'xyz',['old','new','other','unregistered']):
    reference={'x':'new' if at>=5 else 'old','y':'other'} if at else {}
    add(18,dict(rules=rules,region=region,at=at,code=code),[reference.get(region)==code,False])
for raw,m,variant,active in product([0,1,2,3,2**128,U],[0,1,10**18,15*10**17,2**128-1,2**128],['Asset','Stablecoin'],flags):
    valid=active and variant=='Asset' and m in range(1,2**128) and raw*m<=U
    add(19,dict(raw=str(raw),multiplier=str(m),variant=variant,registryActive=active),
        [str(raw),str(int(Fraction(raw*m,10**18))),False,False] if valid else None)
table=Path('cas.tsv').read_bytes()
assert hashlib.sha256(table).hexdigest()=='50ff0d5448b9154e24e8dc6605b88dc830667273f9bdff4d0958f4e203398cbf'
if len(sys.argv)==2:
    src=Path(sys.argv[1]).read_bytes()
    assert hashlib.sha1(b'blob %d\0'%len(src)+src).hexdigest()=='43bd8d1db4d5fbb2d46f0e97312a62ba28120d9a'
    names=[]
    for line in src.decode().splitlines():
        if line.startswith('## 4.'):break
        h=re.match(r'^### (3\.\d+) ',line)
        if h:section=h[1]
        name=re.match(r'^\s*function\s+(\w+)\(',line)
        if name:names.append([section,name[1]])
    assert names==[row.split('\t')[:2] for row in table.decode().splitlines()[1:]]
requests=''.join(json.dumps([i,x])+'\n' for i,x,_ in checks)
out=subprocess.run(['node','evaluator.mjs'],input=requests,text=True,capture_output=True)
if out.returncode:raise RuntimeError(out.stderr)
counts=collections.Counter()
for (i,x,expected),line in zip(checks,out.stdout.splitlines(),strict=True):
    actual=json.loads(line)
    assert json.dumps(actual,sort_keys=True)==json.dumps(expected,sort_keys=True),(i,x,expected,actual)
    counts[i]+=1
print(sum(counts.values()),counts)
notes=[
('Role x eligibility vs independent bit masks','Mock field policy, no authenticated roles.'),
('Boolean eligibility matrix and explicit expiry boundary','Integer timestamps, supplied revocation status.'),
('All send/cancel orders, ties and cutoffs vs event timeline','One ID, permanent cancellation.'),
('Cartesian product of 8 identities vs tuple equality','Distinct contract, chain or version. Symbols are never identifiers.'),
('Price age interval vs scalar cutoff including future values','Integer timestamps and maxAge 10.'),
('Quote update, expiry and gap vs decimal arithmetic','Two exact decimal quotes and four raw amounts.'),
('Python Fraction quotient and exact residual numerator','Off-chain unbounded product, uint256 operands.'),
('Every correction permutation vs date-indexed replay','Single key plus conflicting tie.'),
('Exhaustive three-entry state assignment vs per-state sums','Three fixed amounts, one token.'),
('Root and price ages vs independent valid-time sets','Age caps 5 and 10, absent and future times included.'),
('Monthly replay vs explicit expected statements','One sale and one partial refund.'),
('Exact aggregate subtraction vs omitted contributor and controls','Leak when two overlapping sets differ by one member with stable exact values.'),
('All 16 requested masks vs role-specific expected mask','Flat scalar records only.'),
('Copies vs upstream-label incidence','Root labels are supplied.'),
('Repeated observations vs unique pool and amount pairs','Single observation time and asset. Conflicting copies held.'),
('Missing inputs vs explicit provider table with observed zero','Three-provider sample, no interpolation.'),
('JS decimal JSON to hex vs Python integer formatting','Canonical unsigned decimal strings and out-of-domain neighbors.'),
('As-of rule lookup vs jurisdiction registry','Synthetic codes only. No legal conclusion.'),
('Pinned BEP-702 declaration inventory and exact forward conversion','Metadata and arithmetic only. No ABI, activation, real balances or network.')]
assert len(counts)==len(notes)==19
results=[dict(id=i,status='PASS',cases=counts[i],method=notes[int(i[1:])-1][0],limit=notes[int(i[1:])-1][1]) for i in sorted(counts)]
Path('results.json').write_text(json.dumps(results,indent=2)+'\n')
