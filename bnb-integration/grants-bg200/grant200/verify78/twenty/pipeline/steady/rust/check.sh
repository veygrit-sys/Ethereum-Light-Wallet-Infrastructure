#!/bin/sh
set -eu
cd "$(dirname "$0")"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
sh run.sh --archives > "$work/archives.json"
cmp "$work/archives.json" archives.json
# Check the unavailable-compiler branch without falling back to any installer.
if RUSTC="$work/no-rustc" sh run.sh --run "$work/unavailable" > "$work/status"; then
    echo "missing compiler incorrectly accepted" >&2
    exit 1
else
    code=$?
    [ "$code" -eq 2 ] && [ ! -e "$work/unavailable" ] || exit 1
fi
python3 -I -B - "$work/status" <<'PY'
import json, sys
from pathlib import Path
e = json.loads(Path(sys.argv[1]).read_text())
assert e["rust_ready"] is False and e["rust_measured"] is False
assert e["reason"] == "no local non-proxy rustc found"
assert e["input_manifest_sha256"] == json.loads(Path("host.json").read_text())["input_manifest_sha256"]
PY
echo "Checked prior C++ receipts, 96 archived timings and missing-compiler guard."
