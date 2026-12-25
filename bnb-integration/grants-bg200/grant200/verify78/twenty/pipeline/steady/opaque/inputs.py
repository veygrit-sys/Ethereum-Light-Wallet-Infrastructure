"""Full-file workload without a single decimal digit in any identifier."""
from pathlib import Path
import random,sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
import fixtures
def generate(folder):
    out={}
    for kind in fixtures.kinds:
        key='opaque-'+kind
        p,rows=fixtures.fixture('combined',kind)
        alphabet='abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
        rng=random.Random(436025)
        ids={}
        for r in rows:
            old=r['id']
            if old not in ids:
                prefix=rng.choice(['確認/','π-','s"','\\','\t','𠀋','é','e\u0301','ü',''])
                ids[old]=prefix+''.join(rng.choices(alphabet,k=rng.randint(11,30)))
            r['id']=ids[old]
        assert len(set(ids.values()))==len(ids)
        assert not any(any(48<=i<=57 for i in fixtures.pack(v)) for v in ids.values())
        req=fixtures.pack(dict(p=p,rows=rows))
        expected,counts=fixtures.oracle(p,rows)
        reply=fixtures.pack(expected)
        assert counts==json.loads((Path(__file__).resolve().parents[3]/'manifest.json').read_text())['combined-'+kind]['counts']
        out[key]=dict(n=len(rows),counts=dict(counts),bytesIn=len(req),bytesOut=len(reply),
                      inputSHA=fixtures.digest(req),responseSHA=fixtures.digest(reply))
        with (folder/key).open('xb') as f:f.write(req)
        del req,reply,expected,rows,ids
    print(json.dumps(out,indent=2))
if __name__=='__main__':generate(Path(sys.argv[1]))
