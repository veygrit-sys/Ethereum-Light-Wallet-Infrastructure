"""Offline LW-007 and LW-009 replay. Use pinned local inputs, with no RPC access."""
import argparse
import csv
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import zlib

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "research" / "replay-20261224"
LOCK = json.loads(BASE.with_suffix(".inputs.json").read_text())["sources"]
NAMES = {"pinterface": "proof.py", "winterface": "recovery.mjs", "observation": "capture.gz"}
# The archive identifies these execution headers. No consensus sync is performed.
ANCHORS = (
    (26682736, "finalized", "0xc8f38bc13c886ee7dbeaa370b9796cf88392f71109c19fc4559ffd2aa7b44a70",
     "0xbde3ba1c6946b43c6e389fb59039dd7fbb1657cd4bfe125f1b14c7cf4959d12f"),
    (26682808, "latest", "0x60030ab73e37f277608abc9557691598b621d2cf0de4004da5fe0cbad0f9dfe4",
     "0x1e7d7b765a70d5a5ebba4ffd1f6ee10b073edf8acb02c4cde2f3db8916d3e9fa"),
)


def check(condition, message):
    if not condition:
        raise ValueError(message)


def verify_blob(pin, data):
    blob = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
    check(blob == pin["blob"], "source blob mismatch: " + pin["id"])


def stage(args, tmp):
    """Only the three immutable files listed in the replay manifest enter the sandbox."""
    check(len(LOCK) == 3 and {p["id"] for p in LOCK} == NAMES.keys(), "pin set")
    for pin in LOCK:
        if args.checkout_root:
            data = subprocess.check_output([
                "git", "-C", str(args.checkout_root / pin["repo"]), "show",
                pin["commit"] + ":" + pin["path"]])
        else:
            data = (args.snapshot_root / pin["repo"] / pin["path"]).read_bytes()
        verify_blob(pin, data)
        (tmp / NAMES[pin["id"]]).write_bytes(data)


def load(tmp):
    for pin in LOCK:
        verify_blob(pin, (tmp / NAMES[pin["id"]]).read_bytes())
    spec = importlib.util.spec_from_file_location("pinned_proof", tmp / "proof.py")
    proof = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(proof)
    capture = json.loads(gzip.decompress((tmp / "capture.gz").read_bytes()))
    check(str(capture["chainId"]) == "1" and capture["version"] == "helios-0.12.2", "capture")
    rows = capture["blocks"]
    for row, (height, tag, block_hash, root) in zip(rows, ANCHORS, strict=True):
        pinned = dict(row, second_hash=block_hash, second_state_root=root)
        check(row["tag"] == tag and proof.check_header(pinned) == height, "header or tag")
    return proof, rows


def context(i):
    height, _, block_hash, root = ANCHORS[i]
    return dict(chainId=1, blockNumber=height, blockHash=block_hash, stateRoot=root,
                scheme="offline-p", revision=i + 1)


def reference(row):
    fields = []
    for item in row["helios"]:
        address = item["address"].lower()
        fields.append([address, None, item["balance"]])
        for slot in item["slots"]:
            fields.append([address, slot["key"].lower(), slot["value"]])
    check(len(fields) == len({(a, k) for a, k, v in fields}) == 71, "Helios references")
    return fields


def typed(proof, panel, answers):
    values = iter(answers)
    fields = []
    for address, slots in panel:
        account = next(values)
        balance = str(int.from_bytes(proof.unrlp(account)[1], "big")) if account else None
        fields.append([address, None, balance])
        for key in slots:
            data = next(values)
            value = int.from_bytes(proof.unrlp(data), "big") if data else 0
            fields.append([address, f"0x{key:064x}", str(value)])
    check(next(values, None) is None and len(fields) == 71, "field count")
    return fields


def receive(tmp, i, n):
    """Wallet callback. The saved Helios columns are never used in this function."""
    proof, rows = load(tmp)
    packet = sys.stdin.buffer.read(1048577)
    ctx = context(i)
    panel = proof.panel_of(rows[i]["accounts"])
    cache = proof.View(rows[0], range(n)).cache if n else {}
    try:
        answers = proof.decode(packet, proof.binary(ctx["stateRoot"]), panel, cache)
    except (ValueError, zlib.error) as exc:
        return {"reject": str(exc)}
    return {"context": ctx, "fields": typed(proof, panel, answers)}


def replay(tmp, expected_cases=None):
    from replay_sizes import check_sizes
    proof, rows = load(tmp)
    targets = [proof.View(row, range(64)) for row in rows]
    check(targets[0].panel == targets[1].panel, "query drift")
    frames = []
    for i, (row, target) in enumerate(zip(rows, targets)):
        check(proof.verify_each(target.root, row["accounts"]) == 71, "individual paths")
        for n in ((0, 8, 16, 32, 48, 64) if i == 0 else (0, 64)):
            bases = [proof.View(rows[0], range(n))] if n else []
            frame = proof.packet(target, bases)
            # Check all restored node bytes as well as account and slot values.
            tokens = proof.unrlp(zlib.decompress(frame[65:]))
            cache = bases[0].cache if bases else {}
            for token, (key, expected) in zip(tokens, target.order, strict=True):
                check(proof.restore(token, cache.get(key)) == expected, "restored node")
            (tmp / f"{i}-{n}.bin").write_bytes(frame)
            frames.append(dict(block=i, cached=n, bytes=len(frame), nodes=len(tokens)))
    meta = dict(frames=frames, contexts=[context(0), context(1)],
                tags=[row["tag"] for row in rows], reference=[reference(r) for r in rows])
    wallet = json.loads(subprocess.check_output(
        ["node", str(HERE / "replay_wallet.mjs"), str(tmp), sys.executable],
        input=json.dumps(meta).encode()))
    return {"source_blobs": {p["id"]: p["blob"] for p in LOCK},
            "scope": "Archived headers and tags. No live finality, UI, or network.",
            "LW-007": wallet, "LW-009": check_sizes(proof, rows, targets, expected_cases)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--snapshot-root", type=Path, help="local repo/path files")
    group.add_argument("--checkout-root", type=Path, help="parent of sibling Git checkouts")
    group.add_argument("--receive", nargs=3, help=argparse.SUPPRESS)
    parser.add_argument("--measure", action="store_true", help="print results without comparing receipt")
    parser.add_argument("--check-cases", type=Path, help="compare every decoded frame size with cache.csv")
    args = parser.parse_args()
    if args.receive:
        tmp, index, count = args.receive
        print(json.dumps(receive(Path(tmp), int(index), int(count))))
        return
    with TemporaryDirectory() as tmp:
        stage(args, Path(tmp))
        cases = None
        if args.check_cases:
            cases = {}
            with args.check_cases.open(newline="", encoding="utf8") as fh:
                for row in csv.DictReader(fh):
                    key = (row["design"], row["target"], int(row["cached_accounts"]), int(row["subset_id"]))
                    check(key not in cases, "duplicate paper cache row")
                    cases[key] = int(row["raw_B"])
            check(len(cases) == 640, "expected 640 paper cache rows")
        result = replay(Path(tmp), cases)
    if not args.measure:
        expected = json.loads(BASE.with_suffix(".json").read_text())
        check(result == expected, "receipt differs, compare --measure output and zlib versions")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable Python assertions")
    main()
