"""C++ smoke or genuine Rust/C++ pairs. Host integer ABI, no JSON timing."""
import argparse, ctypes as c, hashlib, json, os, platform, random, shutil
import statistics, subprocess, sys, tempfile, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
PINS = {
    'cpp': '87f08f55846e41b1f37a913fe61f251b4c37f47dbbb53fffbb7926e5d9c7bac4',
    'rs': '4dc031c27d6ad15fc1e4e96d0fb702e0149b02d8298aeae180df09b33ff4a616',
}
B, U, W = c.c_uint8, c.c_uint32, c.c_uint64
MAX = 2**256 - 1
WARM, PAIRS = 4, 24
os.environ.update(RUSTUP_AUTO_INSTALL='0', CARGO_NET_OFFLINE='true')


def build(lang, compiler, root):
    path = HERE / ('review.' + lang)
    assert hashlib.sha256(path.read_bytes()).hexdigest() == PINS[lang]
    out = root / (lang + '.so')
    flags = (['-std=c++17', '-Wall', '-Wextra', '-Werror', '-O3', '-fPIC', '-shared']
             if lang == 'cpp' else ['--edition=2021', '--crate-type=cdylib', '-C', 'opt-level=3'])
    subprocess.run([compiler, *flags, str(path), '-o', str(out)], cwd=root, check=True)
    fn = c.CDLL(str(out)).review
    fn.argtypes = [c.POINTER(B), U, c.POINTER(U), c.POINTER(W), c.POINTER(B), U,
                   c.POINTER(W), c.POINTER(W), c.POINTER(B)]
    fn.restype = c.c_int
    return fn


def requests(varied, mixed):
    for i in range(100000):
        j = i - 1 if mixed and i % 10 == 3 else i
        x = (j * 7919) % 100000
        key = (f'東京/{x:06d}:店舗', f'ORD-{x:x}/"v2"', f'{x:07d}',
               f'line\n{x}\\', f'BSC\0{x}', f'{x:08x}-cafe-40fb-8f15-{x:012x}')[j % 6]
        u = ((1 << 231) + 11) * (1 + 43*i % 97 if varied else 1)
        yield key.encode(), u, int(not mixed or i % 10 != 6)


def cases():
    limit = ((1 << 231) + 11) * 97
    for varied in (False, True):
        for mixed in (False, True):
            rows = list(requests(varied, mixed))
            total = sum(u for _, u, _ in rows)
            name = ('varied' if varied else 'fixed') + ('-mixed' if mixed else '-fit')
            yield name, rows, total*71//100 if mixed else total, limit


def edges():
    yield [(b'x', 3, 0), (b'x', 4, 1), (b'x', 3, 1), (b'x', 2, 0),
           (b'y', 0, 1), (b'y', 1, 1), (b'z', 1, 1)], 3, 3
    yield [(b'a', MAX, 1), (b'b', 1, 1)], MAX, MAX
    yield [(b'a', 1, 1), (b'b', 2**192 - 1, 1)], 2**192, MAX
    yield [(b'0', 1, 1), (b'00', 1, 1), (b'a'*1024, 1, 1),
           ('é'.encode(), 1, 1), ('e\u0301'.encode(), 1, 1)], 5, 5
    rng = random.Random(702)
    for _ in range(100):
        rows = [(str(rng.randrange(48)).encode(), rng.getrandbits(rng.randrange(257)),
                 rng.randrange(2)) for i in range(256)]
        yield rows, rng.getrandbits(256), rng.getrandbits(256)


def limb(v):
    return v.to_bytes(32, 'little')


def encode(rows, cap, limit):
    ids, amounts, flags, statuses, balances = (bytearray() for _ in range(5))
    offsets = [0]
    accepted = set()
    for key, u, allowed in rows:
        ids.extend(key)
        offsets.append(len(ids))
        amounts.extend(limb(u))
        flags.append(allowed)
        if key in accepted:
            code = 1
        elif not allowed:
            code = 2
        elif u == 0 or u > min(cap, limit):
            code = 3
        else:
            cap -= u
            accepted.add(key)
            code = 0
        statuses.append(code)
        balances.extend(limb(cap))
    return ids, offsets, amounts, flags, balances, statuses


def trial(fns, rows, cap, limit, record=False):
    ids, offsets, amounts, flags, balances, statuses = encode(rows, cap, limit)
    n = len(rows)
    args = ((B*len(ids)).from_buffer(ids), len(ids), (U*(n+1))(*offsets),
            (W*(4*n)).from_buffer(amounts), (B*n).from_buffer(flags), n,
            (W*8).from_buffer_copy(limb(cap) + limb(limit)))
    out = (W*(4*n))(), (B*n)()
    original = [bytes(a) for a in args if not isinstance(a, int)]
    raw = {lang: [] for lang in fns}
    for r in range(WARM+PAIRS if record else 1):
        for lang in (list(fns)[::-1] if r % 2 else list(fns)):
            for b in out:
                c.memset(b, 0xa5, c.sizeof(b))
            fn = fns[lang]
            start = time.perf_counter_ns()
            ok = fn(*args, *out)
            elapsed = time.perf_counter_ns() - start
            assert ok == 1 and bytes(out[0]) == balances and bytes(out[1]) == statuses
            assert original == [bytes(a) for a in args if not isinstance(a, int)]
            if record and r >= WARM:
                raw[lang].append(elapsed)
    if not record:
        for idx, j, val in ((2, 1, 0), (2, 1, len(ids) + 1), (4, n - 1, 3)):
            old = args[idx][j]
            args[idx][j] = val
            for fn in fns.values():
                assert fn(*args, *out) == 0
            args[idx][j] = old
        return
    return dict(n=n, input_sha256=hashlib.sha256(b''.join(original)).hexdigest(),
                output_sha256=hashlib.sha256(balances+statuses).hexdigest(),
                counts=[statuses.count(i) for i in range(4)],
                ns={lang:dict(median=statistics.median(v), p95=sorted(v)[22], samples=v)
                    for lang, v in raw.items()})


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('--cpp-smoke', action='store_true')
    opt = a.parse_args()
    if not __debug__ or sys.platform != 'linux' or platform.machine() != 'x86_64':
        sys.exit('Python assertions and Linux x86-64 required')
    tools = {'cpp':shutil.which('g++')}
    if not opt.cpp_smoke:
        rust = shutil.which(os.environ.get('RUSTC', 'rustc'))
        if not rust or Path(rust).resolve().name == 'rustup':
            print(json.dumps(dict(rust_measured=False, status='real local rustc required')))
            return 2
        tools['rs'] = rust
    with tempfile.TemporaryDirectory() as d:
        fns = {lang:build(lang, tool, Path(d)) for lang, tool in tools.items()}
        versions = {lang:subprocess.check_output([tool, '--version'], text=True).splitlines()[0]
                    for lang, tool in tools.items()}
        for k, spec in enumerate(edges(), 1):
            trial(fns, *spec)
        results = {key:trial(fns, rows, cap, limit, True) for key, rows, cap, limit in cases()}
    print(json.dumps(dict(rust_measured='rs' in fns, compilers=versions, sources=PINS,
                          warmups=WARM, runs=PAIRS, edge_batches=k, cases=results), indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
