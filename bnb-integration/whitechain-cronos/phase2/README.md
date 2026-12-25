# Phase 2 — Whitechain / Cronos grant research (2026-12-25)
## Reproduction
Node 24.24.0, Python 3.12.16, OpenSSL libcrypto with EVP KECCAK-256 provider. No paid services, installation, live RPC, signing, or settlement. From repository root:

```sh
node --test bnb-integration/sdk.test.ts bnb-integration/whitechain-cronos/research.test.ts bnb-integration/whitechain-cronos/phase2/research.test.mjs
# Fetch the eight pinned input files from their original repos to a separate directory (layout in PINS):
python3 bnb-integration/whitechain-cronos/phase2/proof_replay.py /path/to/phase2-input
for mode in ordinary wide; do
  for engine in ts wasm; do
    node bnb-integration/whitechain-cronos/phase2/bench.mjs "$mode" "$engine"
  done
done
```
Source pins: proof/ = veygrit-sys/Ethereum-State-Proof-Compression commit 29a67277b0772bbad711c96470b2b8f4bc5677ab; bootstrap/ = whitechain-labs/whitechain-bootstrap commit d3d8a46c64de22feff0207906d383a63eb209331. All 8 Git blob hashes in proof_replay.py are verified before parsing/executing. The upstream proof implementation is not vendored. For the local EVP compatibility layer, Keccak empty and abc known-answer tests pass.

## WC-05 — L1/L2 integrity (partial)
Actual official mainnet and testnet rollup configuration and L1 addresses have been pinned and checked for chain IDs, genesis identifiers, Portal and SystemConfig consistency, and dispute contract presence. Mainnet L2 genesis 50,961,390 (L1 block 26,274,053). This is published configuration, not verification of the state root or canonical finalized L1 state. The L1 dispute game factory and registry are scope bindings—not a proof of their current state. Single-chain V0 output commitment recomputation and message passer account MPT verification implemented with upstream verifier; 2 synthetic positive controls and 18 negative cases. Trusted anchor must separately be derived from authenticated finalized L1 data, respected game type, valid game status, delay, correct chain/block and root. No L1 commitment acquisition or game state verifier implemented. Do not trust caller JSON merely because its fields match configuration. Real Whitechain EIP-1186 proof not obtained; collect actual post-migration header, message passer account proof, target account/storage proofs, authenticated L1 accepted output and receipt/contract state evidence before claiming real validation. Do not conflate L2 block number with finalized L1 block number. Super-root games are outside scope. Actual archived Ethereum fixture checked as positive control only.

## WC-06 — benchmark (partial, Ethereum control)
One archived Ethereum block 21,925,176, 2 accounts and 1 storage path; same proofs and same local environment. 7 trials x 60 repetitions; cold RLP cache for each repetition. JSON parse plus proof verification median 0.442 ms separate paths vs 0.435 ms shared (~1.02x, noisy); Python traced peak 51,181 vs 54,909 bytes (7.3% increase, NOT RSS); zlib6 canonical JSON 8,975 vs packet 7,613 bytes (15.2% less). Packet bytes are offline codec bytes excluding acquisition/HTTP overhead; timing is path verification not packet end-to-end. No Whitechain performance claim. Peak memory reduction not achieved. Observer: local proof consumer plus untrusted RPC; no traffic confidentiality claim.

## CR-05 — durable concurrent reservations (local pass)
SQLite WAL, synchronous FULL, BEGIN IMMEDIATE, atomic insert and debit, chain/token/payer/nonce unique, same fingerprint replay returns duplicate (historical remaining, NOT live available budget); altered intent raises. Immutable policy per chain/asset/payer prevents revision resetting the budget. 8 worker threads with eight independent DB connections, 3,200 attempts on 2,000 distinct nonces, 1,000 accepted unique local reservations within the 1,000-unit limit; reopen and nonce conflicts, revision rejects, process exit with uncommitted debit rolled back. One shared local DB only; no multi-host distributed ledger, signer authentication, release/refund, reconciliation, or actual on-chain nonce checking. No settlement; every result action:false. Caller supplies trusted policy and time. Observer: local operator sees all requests.

## CR-06 — x402 wire adapter (partial)
Official Cronos facilitator docs use x402Version 1 with /v2/x402/verify, exact, cronos-mainnet/testnet and USDC.e contract addresses. This version is not generic x402 v2 (CAIP-2). makeVerifyRequest checks a deliberately strict JSON subset (canonical JSON.stringify text, standard Base64, fixed-width fields, equality with exact requested amount, time and chain/asset/payer/recipient). It returns the documented request envelope for a future authenticated verifier with explicit not_verified and action:false. It rejects duplicates in JSON by requiring exact reserialization. It does not execute network requests, check EIP-712 signatures, generate authorizations, validate remote responses, or support /settle. Mock zero signature is deliberately accepted only as an unverified envelope; never pass to ledger as authenticated authorization. Ledger and wire adapter are independent research components; verified-signature binding, persistent cross-service reconciliation and authenticated settlement remain required. No real USDC.e transfer.

## CR-07 — comparison (partial)
Existing local preflight TS vs WASM; independent Node processes, same JSON input/output and deterministic output hashes, 50,000 rows per workload, alternate chain/rejections/variable IDs, 7 samples. Ordinary 178.03 vs 127.15 ms median (~1.40x observed); process peak RSS 288,196 vs 293,476 KiB (increase). Wide 166.68 vs 114.70 ms both use identical BigInt fallback; difference reflects runtime noise, NOT WASM speedup. RSS 327,472 vs 327,564 KiB. See raw sample files. No 20x claim, no memory reduction, no apples-to-apples official SDK benchmark. Official Crypto.com facilitator client requires dependencies and its remote signature verification/settlement is a different scope; not installed or executed. Local persistent reservation tests are separate from preflight-only benchmark.

## 日本語
追加5項目を進めた。並行決済・二重使用防止は単一SQLite台帳の範囲で再現できた。他の4項目は部分達成：Whitechain公式設定・合成OP出力と既存Ethereum実証明の照合、ローカル実測、Cronos公式x402 v1形式への事前変換、既存ローカルSDKの比較。Whitechain実状態証明とEthereum L1確定性、実ネットワークの性能、公式facilitator署名・実決済、公式SDKとの同条件比較は未検証。メモリ削減20倍高速化を主張しない。既存研究のIDと未完了台帳を保持し、新規定理・解決数は追加しない。実施結果は proof-results.json / bench-results.jsonl / evidence.json に記録。

## Sources
- https://github.com/whitechain-labs/whitechain-bootstrap/tree/d3d8a46c64de22feff0207906d383a63eb209331
- https://docs.whitechain.io/build/bridge/bridge-assets
- https://specs.optimism.io/fault-proof/stage-one/optimism-portal.html
- https://github.com/crypto-org-chain/cronos-docs/blob/gitbook/cronos-x402-facilitator/api-reference.md
- https://www.npmjs.com/package/@crypto.com/facilitator-client
