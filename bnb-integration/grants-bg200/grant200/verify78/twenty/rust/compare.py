"""Offline sparse-ID budget review. Stdout is one JSON document."""
import argparse, ctypes as c, hashlib, json, os, platform, shutil, statistics
import subprocess, sys, tempfile, time
from pathlib import Path

KERNELS = Path(__file__).resolve().parents[2] / "tenfold" / "kernels"
PINS = {
    "kernel.rs": "d5ad52c5646f142eff05d7c8cf9ce73fbe9a5e8df3361610db3e43f72d53b226",
    "kernel.cpp": "39ef4b78d3705a489b638e768eb5159b07eee511c697ce54d8a6d38b1976e60a",
}
U, Q, B = c.c_uint32, c.c_uint64, c.c_uint8
N, WARM, PAIRS = 100000, 4, 24
os.environ.update(RUSTUP_AUTO_INSTALL="0", CARGO_NET_OFFLINE="true")

def build(name, compiler, directory):
    dest = directory / (name + ".so")
    args = (["--edition=2021", "--crate-type=cdylib", "-C", "opt-level=3", str(KERNELS/"kernel.rs")]
            if name == "rust" else
            ["-std=c++17", "-O3", "-fPIC", "-shared", str(KERNELS/"kernel.cpp")])
    subprocess.run([compiler, *args, "-o", str(dest)], cwd=directory, check=True)
    fn = c.CDLL(str(dest)).review
    fn.argtypes = [c.POINTER(U), c.POINTER(U), U, Q, U, U, c.POINTER(Q), c.POINTER(B)]
    fn.restype = c.c_int
    return fn

def fixtures():
    # Increasing uint32 with unequal gaps, spanning both sides of 2**31.
    ids = [7 + 41011*i + (37*i)%59 for i in range(N)]
    fixed = [17]*N
    varied = [1 if i%10 < 7 else 97 if i%10 == 9 else 2 + (43*i)%51 for i in range(N)]
    m = N//2
    varied[m:m+4] = [97, 1, 60, 2]
    yield "fixed-fit", ids, fixed, sum(fixed), 17
    yield "fixed-hold", ids, fixed, 17*m+3, 17
    yield "skew-fit", ids, varied, sum(varied), 0
    yield "skew-resume", ids, varied, sum(varied[:m])+3, 0

def run_case(name, ids, values, cap, fixed, functions, timing):
    assert len(ids)==len(values)==N and 0<=cap<2**64
    assert 0<=ids[0] and ids[-1]<2**32 and all(x<y for x,y in zip(ids,ids[1:]))
    assert all(0<v<=97 and (not fixed or v==fixed) for v in values)
    # Unbounded integer reference. Debit only accepted payments.
    balances, verdicts, spent = (Q*N)(), (B*N)(), 0
    for i,v in enumerate(values):
        if spent+v<=cap:
            spent+=v
            verdicts[i]=1
        balances[i]=cap-spent
    if name=="skew-resume":
        assert verdicts[N//2:N//2+4]==[0,1,0,1]
    expect = bytes(balances),bytes(verdicts)
    source = (U*N)(*ids),(U*N)(*values)
    src = tuple(map(bytes,source))
    result = dict(case=name,budget=cap,accepted=sum(verdicts),held=N-sum(verdicts),
                  output_sha256=hashlib.sha256(b"".join(expect)).hexdigest())
    if timing:
        result["timings"] = {}
    for mode in ["resident","copy"]:
        copy = mode=="copy"
        args = ((U*N)(),(U*N)()) if copy else source
        out = (Q*N)(),(B*N)()
        dst = ((Q*N)(),(B*N)()) if copy else out
        samples = {k:[] for k in functions}
        for trial in range(WARM+PAIRS if timing else 1):
            order = list(functions)
            for impl in (order[::-1] if trial%2 else order):
                fn = functions[impl]
                for buf in (out+dst if copy else dst):
                    c.memset(buf,0xa5,c.sizeof(buf))
                if timing:
                    start=time.perf_counter_ns()
                if copy:
                    c.memmove(args[0],source[0],4*N)
                    c.memmove(args[1],source[1],4*N)
                status=fn(args[0],args[1],N,cap,97,fixed,dst[0],dst[1])
                if copy:
                    c.memmove(out[0],dst[0],8*N)
                    c.memmove(out[1],dst[1],N)
                if timing:
                    elapsed=time.perf_counter_ns()-start
                    if trial>=WARM:
                        samples[impl].append(elapsed)
                assert status==1 and tuple(map(bytes,out))==expect
                assert tuple(map(bytes,args))==src and tuple(map(bytes,source))==src
        if timing:
            result["timings"][mode]={k:dict(median_ns=statistics.median(v),samples_ns=v) for k,v in samples.items()}
    return result

def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--cpp-smoke",action="store_true",help="only verify C++ results, no timings")
    opts=cli.parse_args()
    if not __debug__ or sys.byteorder!="little" or sys.platform!="linux" or platform.machine()!="x86_64":
        sys.exit("requires Linux x86_64 and Python assertions")
    for f,h in PINS.items():
        if hashlib.sha256((KERNELS/f).read_bytes()).hexdigest()!=h:
            sys.exit("source pin mismatch: "+f)
    tools={"cpp":shutil.which("g++")}
    if not opts.cpp_smoke:
        rust=shutil.which(os.environ.get("RUSTC","rustc"))
        if not rust or Path(rust).resolve().name=="rustup":
            print(json.dumps(dict(rust_measured=False,status="requires installed rustc, set RUSTC to the real compiler")))
            return 2
        tools["rust"]=rust
    if not tools["cpp"]:
        sys.exit("requires g++")
    versions={k:subprocess.check_output([v,"--version"],text=True).splitlines()[0] for k,v in tools.items()}
    with tempfile.TemporaryDirectory() as tmp:
        functions={k:build(k,v,Path(tmp)) for k,v in tools.items()}
        tests=[run_case(*fixture,functions,not opts.cpp_smoke) for fixture in fixtures()]
    print(json.dumps(dict(rust_measured=not opts.cpp_smoke,compilers=versions,source_sha256=PINS,
                          n=N,checks=tests,pairs=0 if opts.cpp_smoke else PAIRS,
                          warmups=0 if opts.cpp_smoke else WARM),separators=(",",":")))
    return 0

if __name__=="__main__":
    sys.exit(main())
