"""Offline preflight, two paired experiments, independent check of receipts."""
import argparse
import array
import ctypes
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import statistics
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
TWENTY = HERE.parents[2]
SPARSE = TWENTY / "rust"
WIDE = TWENTY / "pipeline/rust"
PIN = HERE / "inputs.sha256"
TIMINGS = 24


def sha(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def load(path):
    return json.loads(path.read_text())


def python(path, *args):
    return [sys.executable, "-E", "-B", "-s", str(path), *map(str, args)]


def capture(*cmd):
    return subprocess.check_output(cmd, text=True).strip()


def host():
    if not __debug__ or sys.version_info < (3, 11):
        raise SystemExit("Python 3.11+ with assertions required")
    if sys.platform != "linux" or platform.machine() != "x86_64" or sys.byteorder != "little":
        raise SystemExit("Linux x86-64 required")
    for line in PIN.read_text().splitlines():
        digest, source = line.split("  ")
        assert sha(TWENTY / source) == digest, source


def compiler():
    # A rustup proxy can be a hard link, so resolving symlinks alone is insufficient.
    explicit = os.getenv("RUSTC")
    home = Path(os.getenv("RUSTUP_HOME", str(Path.home() / ".rustup")))
    choices = [explicit] if explicit else [
        shutil.which("rustc"), home / "toolchains/stable-x86_64-unknown-linux-gnu/bin/rustc",
        *sorted((home / "toolchains").glob("*-x86_64-unknown-linux-gnu/bin/rustc")),
    ]
    for raw in choices:
        if not raw:
            continue
        path = Path(raw).expanduser().resolve()
        if not path.is_file() or not os.access(path, os.X_OK) or path.name == "rustup":
            continue
        links = [path.with_name("rustup"), shutil.which("rustup")]
        if any(p and Path(p).exists() and path.samefile(p) for p in links):
            continue
        return path
    return None


def preflight():
    info = {"arch": platform.machine(), "os": platform.system(), "python": platform.python_version(),
            "rust_ready": False, "rust_measured": False, "input_manifest_sha256": sha(PIN)}
    cpp = shutil.which("g++")
    if not cpp:
        return {**info, "reason": "g++ unavailable"}
    target = capture(cpp, "-dumpmachine")
    info.update(cpp=capture(cpp, "--version").splitlines()[0],
                cpp_target=target, cpp_sha256=sha(Path(cpp)))
    version = capture(cpp, "-dumpfullversion", "-dumpversion")
    if not target.startswith("x86_64-") or "linux" not in target or int(version.split(".")[0]) < 8:
        return {**info, "reason": "requires native Linux x86-64 g++ 8+ for this runner"}
    rust = compiler()
    if rust is None:
        return {**info, "reason": "no local non-proxy rustc found"}
    detail = capture(rust, "--version", "--verbose")
    native = re.search(r"^host: (\S+)$", detail, re.M)
    version = re.search(r"^release: (\d+)\.(\d+)", detail, re.M)
    info.update(rust=detail.splitlines()[0], rust_sha256=sha(rust))
    if not native or native[1] != "x86_64-unknown-linux-gnu" or not version or tuple(map(int, version.groups())) < (1, 56):
        return {**info, "reason": "requires native Linux x86-64 GNU rustc with edition 2021"}
    libs = Path(capture(rust, "--print", "target-libdir"))
    if not all(any(libs.glob(pattern)) for pattern in ["libstd-*.rlib", "libcore-*.rlib"]):
        return {**info, "reason": "native target standard library unavailable"}
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        code = root / "probe.rs"
        code.write_text('#[no_mangle] pub extern "C" fn test_len() -> u64 { vec![21_u64, 35].iter().sum() }')
        dest = root / "probe.so"
        subprocess.run([rust, "--edition=2021", "--crate-type=cdylib", "-C", "opt-level=3",
                        code, "-o", dest], cwd=tmp, check=True)
        fn = ctypes.CDLL(str(dest)).test_len
        fn.argtypes = []
        fn.restype = ctypes.c_uint64
        assert fn() == 56
    os.environ["RUSTC"] = str(rust)
    info.update(rust_ready=True, rust_target=native[1])
    return info


def samples(t, sparse):
    values = t["samples_ns" if sparse else "samples"]
    assert len(values) == TIMINGS and all(type(n) is int and n > 0 for n in values)
    assert statistics.median(values) == t["median_ns" if sparse else "median"]
    p95 = sorted(values)[22]
    if not sparse:
        assert p95 == t["p95"]
    return {"median_ns": statistics.median(values), "p95_ns": p95}


def sparse_expected(name):
    # Rebuild the sparse output without importing or executing the timed driver.
    n = 100_000
    amounts = [17] * n
    if name.startswith("skew"):
        amounts = [1 if j % 10 < 7 else 97 if j % 10 == 9 else 2 + (43 * j) % 51 for j in range(n)]
        amounts[50000:50004] = [97, 1, 60, 2]
    cap = sum(amounts) if name.endswith("fit") else sum(amounts[:50000]) + 3
    spent, balances, verdict = 0, array.array("Q"), bytearray()
    for x in amounts:
        admitted = spent + x <= cap
        spent += x if admitted else 0
        balances.append(cap - spent)
        verdict.append(admitted)
    if name == "skew-resume":
        assert verdict[50000:50004] == bytes([0, 1, 0, 1])
    assert balances.itemsize == 8
    return dict(case=name, budget=cap, accepted=sum(verdict), held=n-sum(verdict),
                output_sha256=hashlib.sha256(balances.tobytes()+verdict).hexdigest())


def audit(sparse, wide, info=None):
    a, b = load(sparse), load(wide)
    paired = info is not None
    assert a["rust_measured"] is paired and b["rust_measured"] is paired
    assert a["source_sha256"] == load(SPARSE / "smoke.json")["source_sha256"]
    assert a["n"] == 100000 and a["pairs"] == (TIMINGS if paired else 0)
    assert a["warmups"] == (4 if paired else 0)
    assert set(a["compilers"]) == ({"cpp", "rust"} if paired else {"cpp"})
    assert set(b["compilers"]) == ({"cpp", "rs"} if paired else {"cpp"})
    assert a["compilers"]["cpp"] == b["compilers"]["cpp"]
    if paired:
        assert info["rust_ready"] is True and info["rust_measured"] is False
        assert info["input_manifest_sha256"] == sha(PIN)
        assert a["compilers"]["cpp"] == info["cpp"]
        assert a["compilers"]["rust"] == b["compilers"]["rs"] == info["rust"]
    names = ["fixed-fit", "fixed-hold", "skew-fit", "skew-resume"]
    assert [r["case"] for r in a["checks"]] == names
    timings = {}
    for row in a["checks"]:
        name = row["case"]
        assert {k:v for k,v in row.items() if k != "timings"} == sparse_expected(name)
        if not paired:
            assert "timings" not in row
            continue
        assert set(row["timings"]) == {"copy", "resident"}
        for mode, t in row["timings"].items():
            assert set(t) == {"cpp", "rust"}
            timings["sparse/"+name+"/"+mode] = {k:samples(v, True) for k,v in t.items()}
    capture(*python(WIDE / "audit.py", wide))
    for name, case in b["cases"].items():
        timings["wide/"+name] = {("rust" if k == "rs" else k):samples(v, False)
                                for k,v in case["ns"].items()}
    if paired:
        assert len(timings) == 12
        for t in timings.values():
            t["cpp_median_over_rust_median"] = t["cpp"]["median_ns"]/t["rust"]["median_ns"]
    return dict(rust_measured=paired, sparse_cases=4, wide_cases=4,
                paired_conditions=12 if paired else 0, observations=576 if paired else 96,
                sparse_sha256=sha(sparse), wide_sha256=sha(wide), timings=timings)


def main():
    parser = argparse.ArgumentParser()
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--probe", action="store_true")
    modes.add_argument("--archives", action="store_true")
    modes.add_argument("--run", type=Path, metavar="NEW_DIRECTORY")
    modes.add_argument("--audit", type=Path, metavar="PAIRED_DIRECTORY")
    args = parser.parse_args()
    host()
    if args.archives:
        report = audit(SPARSE / "smoke.json", WIDE / "cpp-smoke.json")
        print(json.dumps(report, indent=2))
        return 0
    if args.audit is not None:
        base = args.audit.resolve()
        report = audit(base / "sparse.json", base / "wide.json", load(base / "host.json"))
        assert report == load(base / "summary.json")
        print(json.dumps(report, indent=2))
        return 0
    info = preflight()
    if args.probe or not info["rust_ready"]:
        print(json.dumps(info, indent=2))
        return 0 if info["rust_ready"] else 2
    base = args.run.resolve()
    base.mkdir(mode=0o700, exist_ok=False)
    (base / "host.json").write_text(json.dumps(info, indent=2)+"\n")
    for script, name in [(SPARSE/"compare.py","sparse.json"), (WIDE/"run.py","wide.json")]:
        with (base/name).open("x") as f:
            subprocess.run(python(script), check=True, stdout=f)
    report = audit(base / "sparse.json", base / "wide.json", info)
    assert info == preflight()
    text = json.dumps(report, indent=2)
    (base/"summary.json").write_text(text+"\n")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
