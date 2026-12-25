#!/bin/sh
# From repository root. No network. New output directory required.
set -eu
if [ "$#" -ne 3 ]; then echo "usage: sh bnb-integration/whitechain-cronos/env-million/run.sh PHASE2_INPUT PHASE3_INPUT NEW_WORK_DIR" >&2; exit 2; fi
P=bnb-integration/whitechain-cronos/env-million
A=$1;B=$2;W=$3
test ! -e "$W" || { echo "choose a new work directory" >&2; exit 2; }
mkdir -p "$W"
# The existing TS/WASM implementation is executed only after exact source verification.
test "$(git hash-object lab/sdk.js)" = 1e3743ac7f04c6cdb3bd52ac6465ff8d832bf211
python3 "$P/probe.py" "$W" > "$W/environment.json"
${CXX:-g++} -O3 -std=c++20 -Wall -Wextra -Werror "$P/kernel.cpp" -o "$W/kernel-cpp"
# Use a real, already provisioned Rust compiler path, not rustup or a download.
if [ -n "${RUSTC:-}" ] && [ -x "$RUSTC" ] && [ "$(basename "$(readlink -f "$RUSTC")")" != rustup ]; then
  "$RUSTC" --edition=2021 -C opt-level=3 "$P/kernel.rs" -o "$W/kernel-rust" > "$W/rust.log" 2>&1
else printf '%s\n' 'Rust not provisioned: no Rust execution' > "$W/rust.log"; fi
python3 "$P/prepare_data.py" "$A" "$B" "$W" > "$W/data-receipt.jsonl"
python3 "$P/check.py" "$W" > "$W/check-results.json"
python3 "$P/bench.py" "$W" > "$W/bench-results.jsonl"
if [ -n "${VEYG_RESEARCH_ENV:-}" ] && [ -f "$VEYG_RESEARCH_ENV/activate.sh" ] && [ -f research/verification-env/run.py ]; then
  if python3 -B research/verification-env/run.py --env-root "$VEYG_RESEARCH_ENV" > "$W/lean-gate.log" 2>&1; then
    ( . "$VEYG_RESEARCH_ENV/activate.sh"; lean -j2 "$P/Budget.lean" ) > "$W/lean.log" 2>&1
    if grep -Ei 'sorry|admit|warning:|error:' "$W/lean.log"; then echo 'Lean audit not passed' >&2; exit 3; fi
    echo 'Lean compiler ran; inspect exact axiom log before claiming proof' >> "$W/lean.log"
  else echo 'sealed gate failed; candidate not compiled' > "$W/lean.log"; fi
else echo 'sealed Lean environment unavailable; candidate not compiled' > "$W/lean.log"; fi
