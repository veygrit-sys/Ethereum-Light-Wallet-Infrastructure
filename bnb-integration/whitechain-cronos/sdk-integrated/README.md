# Cronos local SDK integration experiment (2026-12-26 JST)

Status: bounded offline experiment, not production SDK or settlement; performance target **not achieved**. Existing reference remains the supported default. Parent: `36f4a96c65ba5696435e701b45dc31eff765e3ec`.

## Implementation

- `preflight-native.mjs`: use previous C++ fixed-width kernel for canonical JSON preflight after structural checks. Independently recompute budget flags with BigInt; native output cannot authorize a payment. Current adapter duplicates work and adds I/O.
- `ledger-fast.mjs`: prefetched nonce lookup with SQLite WAL, FULL sync and BEGIN IMMEDIATE, same schema, scope, fingerprint and rollback semantics. Exact Number only within safe integer bounds; otherwise BigInt. Local reservation only.
- `native_signature.py`, `verify-batch.mjs`: retain prior EIP-712 serialization, low-s constraints and supplied token domain. Use OpenSSL EC scalar multiplication and an independent ECDSA verification; batch IPC. No on-chain verification, authenticated domain discovery, official facilitator, RPC or settlement.
- `sdk.mjs`: check all signatures before local reservation; no action or settlement. Separate preflight experiment is not the integrated signed pipeline; no production default changes.

## Performance

Five fresh processes per mode and scenario; alternate execution order. End-to-end wall clock includes process startup, reading and writing JSON files. Compared against existing project WASM preflight, existing phase3 batched SQLite, and prior pure-Python recovery batched through the identical wrapper (not official Crypto.com SDK). Synthetic workloads, no live records. Normal values and uint256 values scaled by 2^80; 50,000 preflight rows, 12,000 ledger rows, 128 distinct synthetic signatures per profile. Every output hash matched. No million-row end-to-end claim.

| Profile | Task | Rows | Median speed ratio | Worst observed cross-sample ratio | Ref peak KiB | Native peak KiB |
|---|---|---:|---:|---:|---:|---:|
| ordinary | preflight | 50000 | 0.827x | 0.483x | 111932 | 107968 |
| ordinary | ledger | 12000 | 0.742x | 0.417x | 79564 | 82392 |
| ordinary | signature | 128 | 8.691x | 7.214x | 61468 | 61904 |
| ordinary | integrated | 128 | 10.916x | 7.048x | 62896 | 63496 |
| wide | preflight | 50000 | 1.017x | 0.492x | 114788 | 123052 |
| wide | ledger | 12000 | 0.861x | 0.536x | 78408 | 79268 |
| wide | signature | 128 | 10.335x | 5.227x | 61440 | 61904 |
| wide | integrated | 128 | 11.325x | 7.062x | 62996 | 63628 |

Memory: maximum recorded Node VmHWM; for signature/integrated, sum of Node and Python worker separate maxima (upper bound, not simultaneous measured RSS). Preflight native child peak excluded; memory numbers cannot demonstrate whole-process savings. No 90% savings or stable 20x claim. Ledger and preflight optimizations are experimental regressions on some workloads; do not replace the reference by default.

## Correctness and reproduction

`test.mjs` checks signed output equivalence, replay, tampered signature, incorrect domain, malformed amounts, rollback, schema interoperation and 8 independent simultaneous worker connections making 3,200 attempts per integer profile. Budget permits precisely 500 reservations per profile; all remaining attempts rejected. Local concurrency is not chain-level double-spend prevention. Tests bounded, not formal proofs or external audit.

Run `sh bnb-integration/whitechain-cronos/sdk-integrated/run.sh NEW_WORK_DIR` from repository root with Node 24, Python cryptography, OpenSSL/libcrypto and C++20. Review pinned sources first. Offline only. Fixture uses synthetic signing key and randomized signatures; regenerated hashes will differ. See JSONL for raw samples and environment.json for availability. Rust/cargo, Lean/lake and official facilitator SDK 1.0.4 remain unavailable (offline npm cache miss); no compilation or official benchmark claim. Existing sealed Lean gate still required. No paid services.

## 次の優先課題

1. JSONの中間バッファ・オブジェクト生成を減らし、ネイティブと参照の二重計算を安全性を維持して改善する。
2. 永続台帳の索引・トランザクション境界を改善し、同一耐久性の競合ベンチで比較する。
3. 署名検証のグループ・公開データ共通化と永続ワーカーを試し、個別検証の意味を保持する。
4. Rust・Lean・公式SDKを無料環境に導入後、同一入出力・同一検証範囲で実測する。
5. 100万件の正当な署名と並行台帳の統合評価、全プロセスRSS、実チェーン検証は未実施。20倍と90%は目標。
