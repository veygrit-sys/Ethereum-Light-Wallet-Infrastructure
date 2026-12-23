"""Offline integration checks; no network or automatic source changes."""
import argparse, hashlib, json, re, subprocess, sys, tempfile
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
    print(json.dumps(result,indent=2,sort_keys=True))

if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions must be enabled")
    main()
