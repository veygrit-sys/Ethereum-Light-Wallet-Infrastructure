#!/bin/sh
# From repository root. Local execution only, new output directory; large disk/time requirements.
set -eu
D=bnb-integration/whitechain-cronos/sdk-stream
P=bnb-integration/whitechain-cronos
W=${1:?new work directory}
test ! -e "$W"
test "$(git hash-object AGENTS.md)" = f2ab967b85667b0fe1573478e911df3037024998
test "$(git hash-object bnb-integration/whitechain-cronos/README.md)" = f2ed97c0e5625d9cc5a1c4d9f833a274da9af0ff
test "$(git hash-object bnb-integration/whitechain-cronos/env-million/probe.py)" = 43055ca5fc25df80cb3e8790ddbb6aba69f58b28
test "$(git hash-object bnb-integration/whitechain-cronos/phase2/x402.mjs)" = a579b45f2bba7a9997fe6324ca40871754a28751
test "$(git hash-object bnb-integration/whitechain-cronos/phase3/batch-ledger.mjs)" = 5b206d8b471db39cde71b6a8d108d59fb06e9ec9
test "$(git hash-object bnb-integration/whitechain-cronos/phase3/eip3009.py)" = e77516669f326237f67de9481533b9e5f1a71f0a
test "$(git hash-object bnb-integration/whitechain-cronos/sdk-integrated/ledger-fast.mjs)" = 1afaebfdddefa61a2c3d967a246980fcddb67362
test "$(git hash-object bnb-integration/whitechain-cronos/sdk-integrated/native_signature.py)" = 21a2751a81d37f1af689c958018dbaee460fece5
test "$(git hash-object bnb-integration/whitechain-cronos/sdk-integrated/signed-fixture.py)" = 889e74971c6c803c863175451a02c632caa57188
test "$(git hash-object bnb-integration/whitechain-cronos/sdk-integrated/verify-batch.mjs)" = 0a7e3d1641a8020ac8915bd62544471eec937d85
mkdir -p "$W"
W=$(cd "$W" && pwd)
python3 "$P/env-million/probe.py" "$W/toolchain" > "$W/environment.json"
for p in ordinary wide; do
 python3 "$P/sdk-integrated/signed-fixture.py" "$p" 128 > "$W/$p.json"
done
SDK_WORK="$W" node --test "$D/test.mjs" > "$W/tests.txt"
SDK_WORK="$W" SDK_LAZY=1 node --test "$D/test.mjs" > "$W/lazy-tests.txt"
for p in ordinary wide; do
 python3 "$D/generate.py" "$W/$p.jsonl" 1000000 "$p"
 for task in json ledger; do
  for mode in full stream; do node --max-old-space-size=4096 "$D/bench.mjs" "$mode" "$W/$p.jsonl" "$W/$p.policy.json" "$W/out.jsonl" "$task" >> "$W/million-results.jsonl"; done
  node --max-old-space-size=64 "$D/bounded-bench.mjs" bounded "$W/$p.jsonl" "$W/$p.policy.json" "$W/out.jsonl" "$task" >> "$W/bounded-results.jsonl"
 done
 node --max-old-space-size=32 --max-semi-space-size=2 "$D/lazy-bench.mjs" lazy "$W/$p.jsonl" "$W/$p.policy.json" "$W/out.jsonl" ledger >> "$W/lazy-results.jsonl"
 rm "$W/$p.jsonl" "$W/out.jsonl"
 python3 "$D/generate.py" "$W/$p.jsonl" 50000 "$p"
 for trial in 1 2 3; do
  for mode in reference previous lazy; do node --max-old-space-size=32 --max-semi-space-size=2 "$D/lazy-bench.mjs" "$mode" "$W/$p.jsonl" "$W/$p.policy.json" "$W/out.jsonl" ledger >> "$W/fair-results.jsonl"; done
 done
 for trial in 1 2 3 4 5; do
  for mode in previous cached; do node "$D/integrated-bench.mjs" "$W" "$p" "$mode" 1024 >> "$W/integrated-results.jsonl"; done
 done
 for trial in 1 2 3; do
  for mode in original cached; do node "$D/original-bench.mjs" "$W" "$p" "$mode" 256 >> "$W/original-results.jsonl"; done
 done
 node "$D/integrated-bench.mjs" "$W" "$p" cached 1000000 > "$W/integrated-million-$p.jsonl"
 node "$D/repeated-oracle.mjs" "$W" "$p" 1000000 >> "$W/oracle-results.jsonl"
done
python3 "$D/signature-bench.py" "$W" 1000000 > "$W/signature-results.jsonl"
python3 "$D/check.py" "$W"
