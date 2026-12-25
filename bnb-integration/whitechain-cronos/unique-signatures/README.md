# Unique-signature, native arithmetic, ledger and SDK comparison (2026-12-26 JST)

Parent `f499f318e43fad523a4028e2c737f29ee8ebeaf0`. Local free research only, no real payment, keys in use, funded addresses or settlement. No production default changes.

## 1. One million unique signatures, no signature cache
`unique.cpp` creates distinct SHA-256 digests of sequential 64-bit test IDs and distinct secp256k1 R points (fixed synthetic public test key with known scalar). Generation uses incremental EC point additions; verification independently performs joint EC scalar multiplication for each vector, checks low-s and exact recovery parity. It assumes an authenticated public key supplied in advance, not an arbitrary signer address; this is digest-level synthetic ECDSA, not one million EIP-712 or x402 authorizations. No caching of verification results.
- 1,000,000 generated in 5.80126 s, verification in 67.8005 s using eight threads, 2,008 tampered digest/parity cases rejected.
- Exact uniqueness check on all one million digests and r values; 127 stratified samples independently recovered by old Python reference. 97 MB source deterministic binary excluded from Git.
- 256 distinct vectors, 3 fresh comparisons: pure-Python recovery median 6.779 s, previous native Python recovery 0.2330 s, C++ known-key verification 0.1169 s (1 thread; startup included for C++). ~57.97x versus old Python and ~1.99x versus previous native on this scope. APIs differ: address recovery vs known-key verification, not full SDK speed.
- Process child ru_maxrss 10,624 KiB; not a system-wide RSS measurement.
Reproduce: compile with `g++ -std=c++20 -O3 -Wall -Wextra -pthread unique.cpp -lcrypto -o kernel`; run `kernel generate 1000000 8 FILE`, then `kernel verify 1000000 8 FILE`, and `python3 compare.py FILE ./kernel`. Run from this directory or use absolute paths. No external cryptographic test data.

## 2. Rust vs C++: same actual-data-derived arithmetic inputs
Downloaded official Rust 1.86.0 compiler and std x86_64 GNU archives, verified distribution SHA-256 before install; local prefix only. Lean official release and SDK separately below. Pinned previous million-row binary input receipt; compared same normal and uint256 inputs/flags, 7 fresh processes each, rotated execution order, startup and file input/output included. See existing env-million README for input provenance (archived Ethereum balance/storage values repeated; not on-chain payments).
| Width | Engine | Initial median ms | After Rust optimization median ms |
|---|---|---:|---:|
| uint256 | C++ | 10.682 | 10.402 |
| uint256 | Rust | 41.640 | 8.958 |
| uint256 | JS BigInt | 320.177 | 292.477 |
| uint32 | C++ | 4.350 | 4.545 |
| uint32 | Rust | 10.250 | 3.014 |
| uint32 | TS | 87.199 | 99.017 |
| uint32 | WASM | 90.732 | 95.858 |

Optimized Rust median 32.65x vs BigInt and 32.85x vs TS. Wide worst cross-sample 268.317/17.894 = 14.99x, so minimum 20x not achieved. All outputs identical to prior arbitrary-precision oracle. Rust uses fixed little-endian limb loads and specialized narrow path. Optimized Rust process VmHWM max 1,172 KiB wide/1,204 KiB narrow; C++ 1,724 KiB; JS wide 47,088 KiB, TS narrow 47,476 KiB. This is arithmetic-only binary I/O; not signature or ledger SDK. wait4 inherited high watermark is retained separately.
Reproduce: use original env-million runner inputs, build original C++ and `kernel-optimized.rs` with rustc `--edition=2021 -C opt-level=3`, call existing env-million/bench.py. Use previous pinned data receipt.

## 3. Durable compact ledger
New incompatible schema (do not migrate existing DB automatically): integer scope key, 32-byte BLOB nonce, composite primary key WITHOUT ROWID; compare full exact recipient/amount tuple and immutable policy, eliminating fingerprint hash work. Same FULL WAL, BEGIN IMMEDIATE, atomic batch, replay and historical remaining semantics. No chain-wide claim.
50,000 mixed rows per width, 3 trials, same streaming input/output and heap limits, hash and status counts match.
- ordinary: 1.56x median vs prior lazy ledger, DB 5,828,608 -> 1,032,192 bytes (82.29% smaller).
- wide: 1.48x median vs prior lazy ledger, DB 6,205,440 -> 1,601,536 bytes (74.19% smaller).
- 2 concurrency/rollback tests pass (8 workers x400 attempts per profile, 350 newly accepted after 150 prior reservations), no budget overspend. DB size is not RSS.
Reproduce from previous sdk-stream/generate.py 50000 rows per profile, ledger-bench.mjs lazy/compact, same `--max-old-space-size=32 --max-semi-space-size=2`, node --test ledger-test.mjs.

## 4. Whole SDK process tree RSS
Measured existing persistent SDK native vs cached path, 8,192 repeated authorizations each width, sampled concurrent sum of Node and descendant RSS at 10ms. Initial failed sampler returned zero; retained explicitly invalid, corrected sampler:
- normal 76,548 -> 77,032 KiB; wide 76,684 -> 76,624 KiB. No 90% reduction.
- Native persistent vs cached speed in those single runs 14.82x/14.01x. Same output hash. Unlike arithmetic-only metrics, runtime and Python child included; shared pages may be double-counted and sampling misses peaks. New ledger is not integrated into production SDK.

## 5. Official Crypto.com SDK
Successfully installed exact @crypto.com/facilitator-client@1.0.4 from public npm with --ignore-scripts --no-audit --no-fund, imported, lockfile retained. No remote verify or settle called. `buildVerifyRequest` vs identical 3-field local body construction, 50,000 requests per width, 5 trials, same JSON serialization/hashing and exact output. Normal medians official 114.255 ms, local equivalent 107.976 ms; wide 108.541/109.243 ms. Local policy-plus-builder adds mandatory checks and is not same work (~538/519ms). Ethers (official SDK dependency) independently recovered all 128 synthetic signed EIP-712 inputs per profile. This is not official remote signature verification comparison. SDK verification API delegates to remote facilitator; local arithmetic comparison would be unfair. To reproduce: copy official-package.json and official-package-lock.json to separate directory as package.json/package-lock.json, npm ci --ignore-scripts --no-audit --no-fund (offline cache if available), node official-compare.mjs DIRECTORY FIXTURES.

## 6. Lean
Official Lean 4.30.0, commit d024af099ca4bf2c86f649261ebf59565dc8c622, release asset SHA256 4dad74141c2c119ca1aa626656be83b8e14238afba97271fd7bf1eb3f081b319 verified, compiled LedgerCandidate.lean against bundled Std. Five abstract Nat-model results compile; axioms only propext and Quot.sound; no sorry/admit. Existing sealed Mathlib/SAT/SMT gate absent; candidate only, not promoted to production proof or EX1000. Does not prove SQLite crash atomicity, concurrent linearizability, native integer equivalence, consensus, ECDSA. To reproduce: run official pinned Lean on LedgerCandidate.lean, then restore and run existing sealed gate before formal promotion.

## 7. Remaining limits
Minimum 20x all conditions, whole SDK 90% RSS, one million distinct full x402 authorizations, official remote facilitator comparison and full implementation equivalence remain open. No paid compute or new recurring jobs.
