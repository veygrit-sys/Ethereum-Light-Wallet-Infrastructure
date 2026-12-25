"""Lockstep native-index / Lean / Python comparisons on the same immutable bytes."""
from pathlib import Path
import hashlib, json, os, random, subprocess, sys

if not __debug__:
    raise SystemExit("assertions required")
rng=random.Random(125)
base=[b"", b"a", b"a\0", b"\0a", b"\0", b"\0\0", b"E", b"e", b"\xff", b"\xff\0",
      b"001",b"01",b"1", "支払先".encode(), "e\u0301".encode(), "é".encode()]
keys=base+[rng.randbytes(1+i%129) for i in range(243)]
queries=[(False, False, k) for k in keys]
queries+=[(i%5==1, i%3!=2, k) for i,k in enumerate(keys)]
queries+=[(False, False, k) for k in reversed(keys)]
queries+=[(False, True, k) for k in reversed(keys)]
queries+=[(True, True, k) for k in keys]
queries+=[(False, False, rng.choice(keys)+b"\0") for _ in range(199)]
seen=set()
responses=[]
data=[]
for external,commit,key in queries:
    before=key in seen
    if commit:
        seen.add(key)
    responses.append(f"{int(before)}{int(key in seen)}\n")
    data.append(" ".join(map(str,(int(external),int(commit),*key)))+"\n")
wire="".join(data).encode()
expected="".join(responses).encode()
assert set(responses)=={"00\n","01\n","11\n"}
stream = Path(sys.argv[1]).with_suffix(".trace")
stream.write_bytes(wire)
os.environ["LEAN_TRACE_FILE"] = str(stream)
for exe in [[os.environ["LEAN"],"-j2","Trace.lean"],[sys.argv[1]]]:
    output=subprocess.check_output(exe,input=wire)
    assert output==expected,(exe,len(output),output[:90],output[-90:])
print(json.dumps(dict(queries=len(data),keys_inserted=len(seen),native_routes=2,
    lean_routes=2,mismatches=0,input_sha256=hashlib.sha256(wire).hexdigest(),
    response_sha256=hashlib.sha256(expected).hexdigest()),separators=(",",":")))
