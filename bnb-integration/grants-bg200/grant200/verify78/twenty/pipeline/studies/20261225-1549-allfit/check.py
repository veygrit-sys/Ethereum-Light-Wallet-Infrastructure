"""Full acceptance for fixed and variable amounts, exact detailed file output."""
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from statistics import median
import sys
from tempfile import TemporaryDirectory

BASE = Path(__file__).resolve().parent.parent / "20261225-1549" / "queue-study.py"
spec = spec_from_file_location("queue_study", BASE)
study = module_from_spec(spec)
spec.loader.exec_module(study)

fixtures = Path(sys.argv[1]).resolve()
destination = Path(sys.argv[2]).resolve()
manifest = json.loads(Path("manifest.json").read_text())
cases = ("sparse-fixed", "sparse-varied")
data = []

with TemporaryDirectory() as build, TemporaryDirectory(dir=fixtures) as temporary:
    candidate = study.build(Path(build), "unchanged_pool", *study.GEOMETRY["baseline"])
    outpath = Path(temporary) / "out"
    methods = {"sdk": ["node", "adapter.mjs"], "pool": [candidate]}
    with (destination / "paired.jsonl").open("x") as stream:
        for case in cases:
            expected = manifest[case]
            assert expected["counts"]["accept"] == 100000
            assert study.digest(fixtures / case) == expected["inputSHA"]
            for turn in range(24):
                order = ("sdk", "pool") if turn % 2 == 0 else ("pool", "sdk")
                pair = {}
                for name in order:
                    pair[name], _ = study.run_one(methods[name], fixtures / case, outpath, expected)
                row = dict(case=case, round=turn//12+1, pair=turn%12+1, order=order, **pair)
                data.append(row)
                stream.write(json.dumps(row) + "\n")
                stream.flush()
            assert study.digest(fixtures / case) == expected["inputSHA"]

summary = []
for case in cases:
    for run in (1, 2):
        pairs = [row for row in data if row["case"] == case and row["round"] == run]
        sdk = [p["sdk"]["ms"] for p in pairs]
        pool = [p["pool"]["ms"] for p in pairs]
        sdk_peak = max(p["sdk"]["rss_KiB"] for p in pairs)
        pool_peak = max(p["pool"]["rss_KiB"] for p in pairs)
        ratio = median(sdk) / median(pool)
        wins = sum(s >= 20*p for s, p in zip(sdk, pool, strict=True))
        summary.append(dict(case=case, round=run, ratio=ratio, wins=wins, n=len(pairs),
                            p95_ms={"sdk":max(sdk),"pool":max(pool)},
                            rss_KiB={"sdk":sdk_peak,"pool":pool_peak},
                            stable=ratio>=20 and wins>=11, half=2*pool_peak<=sdk_peak))
print(json.dumps(summary, indent=2))
