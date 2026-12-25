"""Mixed identifiers. Same recipient, amount and replay pattern as combined."""
from pathlib import Path
import sys, hashlib, json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import fixtures
def generate(root):
    out={}
    for k in fixtures.kinds:
        p,rows=fixtures.fixture('combined',k)
        for r in rows:
            key=r['id'][4:]
            n=int(key)%8
            r['id']=('inv-'+key,'受理/'+key+'号','id:'+key+'-EU',key+'\tref',
                     's"'+key+'\\','000'+key,'Α-'+key,key+'-𠀋')[n]
        b=fixtures.pack(dict(p=p,rows=rows))
        d,counts=fixtures.oracle(p,rows)
        t=fixtures.pack(d)
        name='utf8-'+k
        out[name]=dict(n=len(rows),counts=counts,bytesIn=len(b),bytesOut=len(t),
                       inputSHA=fixtures.digest(b),responseSHA=fixtures.digest(t))
        with (root/name).open('xb') as f:f.write(b)
        del p,rows,d,b,t
    print(json.dumps(out,indent=2))
if __name__=='__main__':generate(Path(sys.argv[1]))
