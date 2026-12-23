"""Offline integration checks; no network or automatic source changes."""
import argparse, hashlib, json, re, subprocess, sys, tempfile, shutil
from pathlib import Path
from integration.model import run

ROOT = Path(__file__).resolve().parent
LOCK = json.loads((ROOT/"research/sources.json").read_text())
FEEDBACK = json.loads((ROOT/"research/feedback.json").read_text())

def blob(b):
    return hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest()

def check():
    assert LOCK["owner"] == "veygrit-sys"
    entries = LOCK["sources"]
    assert len({x["id"] for x in entries}) == len(entries)
    # A filesystem snapshot holds one version per path.
    by_path = {}
    for item in entries:
        key = (item["repo"], item["path"])
        if by_path.setdefault(key, item["blob"]) != item["blob"]:
            raise ValueError("conflicting snapshot pins: " + item["path"])
    repos = {x["repo"] for x in entries}
    for x in entries:
        assert re.fullmatch(r"[A-Za-z0-9_-]+",x["repo"])
        assert all(re.fullmatch(r"[0-9a-f]{40}",x[k]) for k in ("commit","blob"))
        p = Path(x["path"])
        assert not p.is_absolute() and ".." not in p.parts
    assert len({x["id"] for x in FEEDBACK}) == len(FEEDBACK)
    for x in FEEDBACK:
        assert x["owner"] in repos and x["reports"]
        assert x["status"] in ("open","bounded_test","model_counterexample")
        assert (ROOT/x["evidence"].split("#")[0]).is_file() and x["acceptance"]
    assert blob(b"") == "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391"

def main():
    ap = argparse.ArgumentParser()
    group = ap.add_mutually_exclusive_group()
    group.add_argument("--checkout-root",type=Path)
    group.add_argument("--snapshot-root",type=Path)
    ap.add_argument("--solvers", action="store_true", help="run independent SymPy SAT and libz3 SMT checks")
    args = ap.parse_args()
    check()
    result = {"ledger_items":len(FEEDBACK),"source_pins":len(LOCK["sources"]),"model":run(),"upstream":"not_run"}
    if args.checkout_root or args.snapshot_root:
        with tempfile.TemporaryDirectory() as tmp:
            files = {}
            for x in LOCK["sources"]:
                if args.checkout_root:
                    b = subprocess.check_output(["git","-C",str(args.checkout_root/x["repo"]),"show",x["commit"]+":"+x["path"]])
                else:
                    b = (args.snapshot_root/x["repo"]/x["path"]).read_bytes()
                if blob(b) != x["blob"]:
                    raise ValueError("source blob mismatch: "+x["id"])
                dest = Path(tmp)/(x["id"]+Path(x["path"]).suffix)
                dest.write_bytes(b)
                files[x["id"]] = str(dest)
            codec = subprocess.check_output([sys.executable,"-B",str(ROOT/"tests/upstream_codec.py"),files["pinterface"]],text=True)
            recovery = subprocess.check_output(["node",str(ROOT/"tests/upstream_recovery.mjs"),files["winterface"]],text=True)
            result["upstream"] = {"verified_blobs":len(files),"codec_cases":int(codec),"recovery_cases":int(recovery),"scope":"synthetic fixtures; recovery uses mock verifier"}
            ex=Path(tmp)/"ex"; ex.mkdir()
            for key,name in [("ex_topics","topics.txt"),("ex_generate","generate.py"),("ex_progress","progress.tsv")]:
                shutil.copyfile(files[key],ex/name)
            output=subprocess.check_output([sys.executable,"-B",files["ex_check"]],text=True)
            receipt=json.loads(Path(files["ex_result"]).read_text())
            assert json.loads(output)==receipt
            # Reconstruct task identities and count from progress, rather than assume a fixed remainder.
            script="""import runpy,csv,json,sys
from pathlib import Path
p=Path(sys.argv[1]); task=list(runpy.run_path(str(p/'generate.py'))['rows']())
d={x['id']:x for x in task}; assert len(d)==1000
last={}
with (p/'progress.tsv').open() as f:
    for row in csv.DictReader(f,delimiter='\t'):
        assert row['id'] in d
        last[row['id']]=row['state']
done={k for k,v in last.items() if v in ('proved','bounded','refuted')}
p0={k for k,v in d.items() if v['priority']=='P0'}
print(json.dumps({'total':len(d),'p0':len(p0),'p0_resolved':len(p0&done),'p0_remaining':len(p0-done),'overall_remaining':len(d)-len(done)}))
"""
            result["ex1000"]=json.loads(subprocess.check_output([sys.executable,"-B","-c",script,str(ex)],text=True))
            result["ex1000"]["reproduced_rational_cases"]=receipt["cases"]
    if args.solvers:
        result["solver_checks"]=json.loads(subprocess.check_output([sys.executable,"-B",str(ROOT/"integration/ex_checks.py")],text=True))
    print(json.dumps(result,indent=2,sort_keys=True))

if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions must be enabled")
    main()
