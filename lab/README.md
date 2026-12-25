# Light wallet lab 2 · offline review

[Standalone HTML](index.html) · [SDK guide](USAGE.md) · [Benchmark results](results.csv) · [Browser checks](browser.log)

Download the HTML and open it in a modern browser with WebAssembly and gzip DecompressionStream. No service, API key, signing, payment or RPC call is required. First run the detailed batch. Use **Reserve speed** for local TS/Wasm execution and six archived SDK runs. **State recovery** reconstructs real Ethereum paths. **RPC privacy** varies the observer window, demand rates and privacy budget.

## Start locally

From the repository or kit root, use Python 3.12, Node 24.24.0 with keccak-256 or the pinned verifier's Python fallback with PyCryptodome. The commands need no registry access.

~~~sh
bash lab/verify.sh
cd lab
npm pack --offline --ignore-scripts
~~~

Install the resulting local package using [USAGE.md](USAGE.md). It exposes TypeScript declarations, compiled ESM and an embedded Wasm loop. The package is private and has no install hooks. The separate HTML application contains additional experiments. Optional browser regression uses Python Playwright and Chromium via CHROMIUM=/path/to/chromium python3 lab/browser.py. To compare generated JS, types and Wasm byte for byte, run bash lab/rebuild.sh with clang and wasm-ld 19.1.2, TypeScript 5.9.3 and GNU coreutils. Override paths with CLANG, WASM_LD and TSC.

## What the measurements mean

The immutable [previous lab](../reviewer/) pins the original worker and its imports. For reproduction, supply the same two external BNB SDK files described there. They are not redistributed. Checkouts require appropriate access. Use fresh output files. The original and optimized JSON paths are preserved.

~~~sh
python3 -B lab/original.py /path/to/typescript/src/x402 > run-a.ndjson
python3 -B lab/measure.py /path/to/typescript/src/x402 io > run-b.ndjson
python3 -B lab/wire.py /path/to/typescript/src/x402 io > run-c.ndjson
~~~

Repeat separately for the second run. All three scripts operate on copies of the worker in a temporary file. Each trial uses a new Node process, validates source IDs, warms up three times at 1,000 rows, rotates three methods and verifies all 100,000 decisions. Before emitting times it also checks balances and accepted rows for detailed output. Each matched trial must have an identical SHA-256 of the actual output bytes. The environment was Node 24.24.0 on Linux x64. The worker uses an address shim for one synthetic BSC token. Native SDK address normalization is excluded. Counts are accepted in full, fixed 1 or variable 1 + (43i mod 97), with the limit exactly the sum. All results are local, with no isolated host guarantee or third-party validation.

- **Vector** compares SDK reserve, compiled TypeScript and Wasm, returning one acceptance byte per request. Unit parsing, validation, allocation and Wasm copying are timed. Fixture creation, JSON, process startup and warm-up are excluded. These restricted uint32 methods have no persistent ledger, expiry, replay or recipient check. They cannot replace the detailed review. Do not generalize their ratios to the whole SDK or to real transfers.
- **JSON** includes parsing and serialization. It compares the detailed SDK adapter with the previous full reviewer and a specialized writer. The adapter assumes a valid synthetic scope. The writer validates the exact row keys, ordering, token, policy, amounts, IDs and recipients. It delegates unsupported inputs to the prior reviewer. Version 2 tests key positions without joining names and builds output from fragments. It can use more peak memory than the previous reviewer. Each output was checked against the same-run adapter. No ratio crosses run boundaries.
- The first two files record 108 trials each. The remaining four record 36 JSON trials each. In results.csv, "new" denotes the prior detailed method, "json" denotes the tested writer, and the ratio uses the first method in that group as the numerator. There are 12 vector trials and six JSON trials per cell. Nearest-rank p95 is the maximum. Process peak RSS includes setup. These samples cannot establish sustained speedups. The archived first lab remains visible as a separate tab.

## State recovery and observation model

The browser decompresses a single dictionary of actual archived Ethereum trie nodes. It materializes paths, retaining shared nodes across blocks 26682736 and 26682808. The code uses the original repository's RLP, trie walker and account parser with a byte-array adapter. Header hashes are pinned. Keccak-256 verifies the state root and all hash-linked references, including one absence proof per block. Each checkpoint has 64 balance checks and seven storage checks against recorded Helios data. Five independent mutations must be rejected. This is a bounded verifier for these paths, with no independent consensus validation or new live observation. The recovery counter measures raw missing node payload only. Dictionary indexes, headers, framing and retries would cost extra.

Keccak uses [js-sha3 0.9.3](https://github.com/emn178/js-sha3/tree/a6f6da7483f2ecd08dff4a100e4537f8042f173d) under the [MIT license](SHA3-LICENSE.txt). The standalone HTML includes the notice. The project pins the original Ethereum fixtures through build.py. Existing source and prior review checkpoints are unchanged.

The privacy tab observes all binary send indicators under either of two fixed independent request rates p. Empty slots are skipped with probability s. The skip count is binomial with parameters n and (1-p)s. Conditional on the count, words are uniform under either law. Hence transcript TV equals half the sum of absolute differences of the count probabilities. The equal-prior identification probability is (1+TV)/2. Bisection over s optimizes only constant independent cover for these two hypotheses. Floating-point calculations are illustrative. The model excludes sizes, addresses, timing and correlated demand. It is separate from the general causal policy theorems. The previous Lean arithmetic checks do not prove this code correct.

Historical grants and research ledgers are unchanged. All browser and numerical checks are internal.

## Canonical JSON v3

Version 2 regressed on variable amounts in the repeat run. Version 3 accepts a narrow input grammar directly, comparing every fixed token and parsing each varying field. The policy prefix, key order, row IDs starting at zero, scope, recipient, exact decimal amounts and total cap must all match. An unexpected character, alternative layout or declined row restarts the full JSON parser and the prior reviewer. A successful fast path emits every balance and copies the validated accepted row array in its original order. Output bytes are identical to the reference for the tested inputs. All three methods in these two runs include encoding the completed output as UTF-8. They start with an in-memory string, excluding file reads, network transport and input byte decoding. Do not compare v3 absolute times with earlier contracts.

The [mutation test](wire-test.mjs) checks valid cases and fallback behavior, including every prefix truncation of a short batch. The [stream implementation](stream.mjs) uses a caller-supplied fallback. In this project it is always the pinned full reviewer. No speedup is assumed for other JSON schemas, multiple assets or mixed decisions.
