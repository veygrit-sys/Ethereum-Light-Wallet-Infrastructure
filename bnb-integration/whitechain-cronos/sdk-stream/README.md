# Cronos SDK streaming and repeated-authorization experiment (2026-12-26 JST)

Parent: `083257bf0f6ca7a9cb005fcf660493877858d3cb`. Research only. No production default changes, actual transfers, remote calls, provider credentials, on-chain nonce or authoritative domain verification. No additional cost. Not an official Crypto.com SDK benchmark. Inputs are synthetic, not real-chain transactions.

## Seven work items
1. Bounded NDJSON reader: 32 KiB input chunks, checked UTF-8, 4 KiB per ledger row, 1,024-row output chunks and backpressure. This is a separate NDJSON adapter, not a parser for arbitrary existing JSON arrays.
2. Schema-compatible durable SQLite writer: original FULL WAL and BEGIN IMMEDIATE semantics, batched inserts, no unnecessary update on unchanged budget, exact safe-integer/uint256 paths. Lazy variant avoids fingerprint computation for previously unseen budget-rejected rows. Fingerprint and conflict checks still happen whenever relevant. Original schema reads the new data.
3. x402: cached successful cryptographic public-key recovery keyed by digest, r, s and v, domain separator cache, bounded entry counts (1024/128). Every request rechecks payload, time and sender. No cached authorization or settlement. Cold unique signatures do not enjoy repeat-hit speed; attacker-controlled long domain strings are an outstanding byte-size bound issue.
4. Persistent Python verifier protocol with per-frame max 8 MiB; preserves previously validated x402 wire/policy shape and per-batch atomicity. Experimental synchronous/serial usage only; worker timeout, restart/recovery and cross-batch atomicity are not production hardened.
5. Bounded memory: compare full materialization with streaming and restricted heap, and separate equal-streaming comparisons. Peak is Linux VmHWM per individual Node process for JSON/ledger, not OS cache or other processes. Signature worker peaks reported separately; integrated total peak RSS not measured.
6. Rust, Lean and Crypto.com facilitator-client 1.0.4: offline probe and local search failed to locate Rust/Cargo/Lean/Lake; official SDK npm cache miss; sealed proof gate absent. No formal proof or official SDK comparison. Do not substitute a different package. Provision verified free offline toolchain/package bundles before executing.
7. Million-row evaluation: both normal and uint256 amounts (multiplication by 2^80), nonsequential IDs, two recipients, variable amounts, duplicates/rejections. One million ledger requests per profile, exact output hash equality across all variants. One million signature/SDK requests per profile are repeated 128 unique signed authorizations per profile, not one million unique signatures; old reference independently verifies 128 and derives repeated epoch output hash for this fixture.

## Measured results

| Profile | Stage | Full/reference RSS KiB | Candidate RSS KiB | Reduction | Wall-clock speed ratio |
|---|---|---:|---:|---:|---:|
| normal | NDJSON processing | 972044 | 67628 | 93.04% | 1.25x |
| uint256 | NDJSON processing | 1044796 | 92756 | 91.12% | 1.08x |
| normal | durable ledger | 917340 | 67128 | 92.68% | 0.97x |
| uint256 | durable ledger | 971752 | 66472 | 93.16% | 0.89x |

Single measured run per variant; full baseline uses readFile/split/map then same 1024-row transactions. Candidate JSON uses bounded reader with 64 MiB V8 old-space limit; ledger lazy variant uses 32 MiB and 2 MiB semi-space. Full baseline uses 4096 MiB limit. Full input and output bytes and status/remaining hashes equal. These memory reductions are against full materialization, not against a prior streaming baseline. They are not evidence for system-wide 90% reduction. Ledger slower on this comparison, no 20x claim.

Equal-streaming ledger benchmark, 50,000 rows, identical heap flags and output, three samples:
| Profile | Reference median ms | Previous optimized median ms | Lazy median ms | Reference/lazy |
|---|---:|---:|---:|---:|
| normal | 739.7 | 589.4 | 524.8 | 1.41x |
| uint256 | 783.5 | 724.1 | 483.7 | 1.62x |

Signature repeated IPC workload at 4096 requests, identical digest/signer outputs:
- normal 12.71x, uint256 9.97x versus previous native recovery; peak Python RSS essentially unchanged. One paired sample/profile.
- million cached signature-only requests completed in 33.98 s / 40.70 s; exact output checked per request against 128 reference signatures.
- no million unique signatures nor stable speed claim.

Integrated x402 shape checks, persistent IPC, FULL WAL reservation and result hashing (no file I/O):
| Profile | Previous native persistent baseline, 1024 requests, 5 trials | Original pure Python baseline, 256 requests, 3 trials | Original worst cross-sample ratio |
|---|---:|---:|---:|
| normal | 4.66x | 30.57x | 27.67x |
| uint256 | 4.59x | 33.77x | 13.79x |

Ratios of medians, not multiplied across experiments. Original pure Python uses subprocess per 128-row batch as in previous research; candidate persistent process. Same transaction chunk size and output hashes. Workload repeats 128 signatures. Worst cross-sample ratio = min reference time/max candidate time; stable 20x not achieved in both integer profiles. Concurrency of other local benchmarks may affect timing. Integrated memory not measured. No official SDK comparison.

Full million local SDK iterations completed (two profiles run concurrently):
- normal 63.44 s, uint256 64.45 s.
- each: 87 new local reservations, 679621 duplicates, 320292 budget rejected; zero settlement.
- output hash matches independent original-reference steady-epoch oracle; oracle is workload-specific, not a million-request original timing or general proof.

## Verification
85 regression tests pass, six additional lazy-variant tests pass (overlap, not 91 distinct tests). Eight independent worker connections x 400 requests per profile: only 500 accepted within local budget; exact outputs, rollback, backwards schema compatibility, malformed UTF-8/row width, signature tamper/recovery parity/domain/window failures checked. Test fixtures generated with synthetic key; signatures are randomized on regeneration. Raw samples and receipts in this directory, `check.py` verifies equality and recomputes ratios.

Reproduce with `sh bnb-integration/whitechain-cronos/sdk-stream/run.sh NEW_WORK_DIR` from repository root. Requires Node 24, Python cryptography and libcrypto locally, gigabytes of free disk. Never use network, paid runners or live tokens. Reproduction runs sequentially unlike the recorded overlapping local jobs, so timings differ. Prior research and its evidence remain unchanged.

## 判定・次の課題
JSONと台帳の全件読込比90%削減は達成。安定20倍・全SDK RSS90%・全件一意署名・公式SDK・Rust/Leanは未達。次は同一ストリーミング条件での性能、署名キャッシュミス時のEC演算とワーカー耐障害性、統合プロセス全体RSS、実データと正式SDK・形式証明の検証を優先する。
