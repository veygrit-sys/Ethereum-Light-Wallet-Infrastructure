#!/bin/sh
# From repository root, offline. Existing provisioned Python cryptography required.
set -eu
P=bnb-integration/whitechain-cronos
D=$P/sdk-integrated
W=${1:?choose new work directory}
test ! -e "$W"
test "$(git hash-object bnb-integration/whitechain-cronos/preflight.mjs)" = a9cd3c98a3630f44291f0641c395dfdbce6162cc
test "$(git hash-object bnb-integration/whitechain-cronos/phase2/x402.mjs)" = a579b45f2bba7a9997fe6324ca40871754a28751
test "$(git hash-object bnb-integration/whitechain-cronos/phase3/eip3009.py)" = e77516669f326237f67de9481533b9e5f1a71f0a
test "$(git hash-object bnb-integration/whitechain-cronos/phase3/batch-ledger.mjs)" = 5b206d8b471db39cde71b6a8d108d59fb06e9ec9
test "$(git hash-object bnb-integration/whitechain-cronos/env-million/kernel.cpp)" = 4cb2122917f3c1f8caa0f6877966fc842731c784
test "$(git hash-object lab/sdk.js)" = 1e3743ac7f04c6cdb3bd52ac6465ff8d832bf211
mkdir -p "$W"
W=$(cd "$W" && pwd)
python3 "$P/env-million/probe.py" "$W/toolchain" > "$W/environment.json"
g++ -O3 -std=c++20 -Wall -Wextra -Werror "$P/env-million/kernel.cpp" -o "$W/kernel-cpp"
for profile in ordinary wide; do python3 "$D/signed-fixture.py" "$profile" 128 > "$W/$profile.json"; done
SDK_WORK="$W" node --test "$D/test.mjs" > "$W/tests.txt"
python3 "$D/bench.py" "$W" > "$W/bench-results.jsonl"
