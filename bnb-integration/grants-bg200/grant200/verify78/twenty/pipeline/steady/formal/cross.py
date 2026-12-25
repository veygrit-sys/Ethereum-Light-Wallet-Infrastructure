"""Compare production span endpoints, the executable Lean planner and filtered JSON."""
from pathlib import Path
import hashlib, itertools, json, os, subprocess, sys
if not __debug__:
    sys.exit("assertions required")
def pack(x):
    return json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
def masks():
    for n in range(9):
        yield from itertools.product((False,True),repeat=n)
    for n in (2047,2048,2049):
        yield [True]*n
        yield [False]*n
        yield [i%2==0 for i in range(n)]
        yield [i%9 not in (1,2,7) for i in range(n)]
def digest(data):
    return hashlib.sha256(data).hexdigest()

source=bytearray()
control=bytearray()
expected=bytearray()
row_count=accepted_count=span_count=0
for j,bits in enumerate(masks(),1):
    u=1 if j%2 else (1<<222)+71
    scope=dict(chain=56,asset="asset",agent="agent",version="v1")
    policy=dict(**scope,**{'from':0},until=120,revoked=False,
                limit=str(u*max(1,len(bits))),single=str(u),recipients=["api","data"])
    pre=b'{"p":'+pack(policy)+b',"rows":['
    rows=[]
    fields=[len(pre)]
    cursor=len(pre)
    spans=[]
    for i,ok in enumerate(bits):
        key=('r-'+str(i),'東京'+str(i),str(i)+'"Z',str(i)+'\n',str(i)+'\\Z')[i%5]
        row=pack(dict(**scope,recipient='api' if ok else 'none',id=key,units=str(u)))
        rows.append(row)
        fields.append(2*len(row)+int(ok))
        if ok:
            if i and bits[i-1]:
                spans[-1][1]=cursor+len(row)
            else:
                spans.append([cursor,cursor+len(row)])
        cursor+=1+len(row)
    wire=pre+b','.join(rows)+b']}'
    assert b','.join(wire[a:b] for a,b in spans)==b','.join(x for x,ok in zip(rows,bits) if ok)
    assert len(spans)<=(len(bits)+1)//2
    assert all(0<=a<=b<=len(wire)<2**32 for a,b in spans)
    control.extend((' '.join(map(str,fields))+'\n').encode())
    expected.extend((','.join(f'{a}:{b}' for a,b in spans)+'\n').encode())
    source.extend(wire+b'\n')
    row_count+=len(bits)
    accepted_count+=sum(bits)
    span_count+=len(spans)

stream=Path(sys.argv[1]).with_suffix(".trace")
stream.write_bytes(control)
os.environ['RANGE_TRACE']=str(stream)
for cmd,data in [([os.environ["LEAN"],"-j1","Trace.lean"],None),([sys.argv[1]],source)]:
    result=subprocess.check_output(cmd,input=data)
    assert result==expected,(cmd,len(result),result[:90])
print(json.dumps(dict(batches=j,positions=row_count,accepted=accepted_count,spans=span_count,
                      input_sha256=digest(source),offsets_sha256=digest(expected),mismatches=0),
                 separators=(',',':')))
