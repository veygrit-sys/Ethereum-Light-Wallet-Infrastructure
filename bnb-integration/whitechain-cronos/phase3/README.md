# Phase 3: verified progress and strict performance targets (2026-12-26 JST)

Previous phase 2 commit b2493a4064ce49c06573805450d7da8998a4899f remains intact. Target: 20x throughput and 90% peak memory reduction simultaneously with comparable semantics. Neither combined target is achieved. No charges, keys with funds, network calls, signing of real transactions, or settlement. No new theorem/Lean claim.

## Reproduce from repository root
Node v24.24.0 (node:sqlite), Python 3.12.16 + existing cryptography package and system OpenSSL EVP KECCAK-256. The scripts use no new dependencies; if unavailable, do not substitute SHA3-256. Obtain the external phase2-input files as in phase2 README and the following phase3-input archives from **veygrit-sys/Ethereum-State-Proof-Compression**, commit 29a67277b0772bbad711c96470b2b8f4bc5677ab. The three archives are not copied into this integration repository, have Git blob hashes pinned in proof_batch.py and are checked before use:
- studies/web-proof-validation/corpus/26074000.json.gz (2759a22a2d8f52eee9af36f3181bb7a1b304ad81)
- studies/web-proof-validation/corpus/26146000.json.gz (a21e8b0f803f66e316f72526a23c15c7ed1d8ab7)
- studies/web-proof-validation/corpus/26218000.json.gz (00b4282325748eb862681edcb1e98c5184ff121d)

```sh
P=bnb-integration/whitechain-cronos/phase3
node --test bnb-integration/sdk.test.ts bnb-integration/whitechain-cronos/research.test.ts bnb-integration/whitechain-cronos/phase2/research.test.mjs "$P/ledger.test.mjs" "$P/envelope.test.mjs"
python3 "$P/signature_test.py"
for mode in baseline memo materialized; do python3 "$P/proof_batch.py" /path/to/phase2-input /path/to/phase3-input "$mode"; done
for w in ordinary wide; do for m in single batch; do node "$P/ledger-bench.mjs" "$m" "$w"; done; done
```

## WC-05: Whitechain actual proof and L1 consistency — partial
No accessible archived Whitechain EIP-1186 state proof with authenticated Ethereum accepted output was located. Existing official Whitechain rollup configuration remains pinned, including the L1 and L2 genesis hashes; not a proof. Expanded actual Ethereum archival replay by 21 distinct block headers and 357 account/storage proof paths; all checked against their archived roots, reconstructed execution header, second archived hash/root, known account and storage values. The archived Ethereum L1 range predates Whitechain genesis; this is an Ethereum control, NOT a validated Whitechain settlement or independently finalized L1. No remote RPC testing. To complete, acquire actual Whitechain post-migration header and message-passer/target proofs, authenticated L1 accepted output and dispute game evidence; establish L1 canonical finality independently. Do not assume a config file is a consensus proof.

## WC-06: streaming and shared computations — partial
Same 21 real archived Ethereum blocks, same 357 paths, output SHA-256 identical across 3 modes and 5 repeats each. Input decompression, header and path verification, JSON output digest included. The materialized comparator loads one 7-block file at a time; streaming uses one record plus bounded look-ahead. Streaming baseline 66.663 ms median, 18,360 KiB process peak RSS; materialized 71.193 ms, 21,384 KiB. Streaming improves speed ~1.07x and memory 14.1% vs materialized. Exact-input hash memo had 2,184 hits / 2,751 misses per run but slowed to 76.499 ms and 18,368 KiB vs streaming baseline; do not adopt as speed optimization. Shared cache scope reset each block. No evidence of 20x or 90% memory reduction. No network transfer/Whitechain performance claim. Observer: local proof consumer, no traffic confidentiality.

## CR-06: EIP-3009 cryptographic layer — local pass, production partial
Native OpenSSL Keccak-256 (known-answer checks), EIP-712 domain/typehash, low-s secp256k1 recovery and independent cryptography ECDSA verification on recovered public key. 16 locally generated synthetic authorizations (8 per Cronos network), 160 rejected mutations (chain, name, version, payee, amount, nonce, expiry, signer, high-s, v). One additional JS envelope bridge test checks phase2 canonical wire shape then calls the Python checker; explicit signature_verified_supplied_domain_only and action:false. Mutation signatures rejected. The domain string and token address are supplied by trusted caller; the actual token DOMAIN_SEPARATOR, contract version, on-chain nonce, balance and facilitator response are not authenticated here. Lab cryptography is not constant-time audited or production-grade; no private key from user, no network, no real transactions. The test key is fixed public test material only. Do not automatically authorize settlement or reserve against untrusted domain/policy.

## CR-05: atomic batches — local pass
Preserves phase2 schema, exact chain/token/payer/nonce fingerprinting, numeric precision, FULL synchronous/WAL. Batches up to 1,024, single BEGIN IMMEDIATE, individual nonce insertion, one budget update, COMMIT before acknowledgement. Policy validation hoisted once; in-chunk conflict rolls all back. This differs from individual durable acknowledgements; a batch must be accepted as a unit. Reopening via old implementation detects replay. Eight separate concurrent SQLite writers, 3,200 attempts and 1,000 accepted unique reservations of one unit; no overspend. No distributed or real chain claim.

## CR-07: same-scope performance — partial
Synthetic but adverse workloads with randomized-form nonces, 2 recipients, duplicate and rejection mix, 12,000 rows each, normal and wide integers. Same stream chunks (512), JSON input/output, FULL synchronous, separate processes, 5 fresh DB trials. Output hashes and counts match exactly (4,521 accepted, 4,479 budget rejects, 3,000 duplicates per mode).
- Ordinary: 280.736 ms -> 112.260 ms, 2.50x; RSS 90,880 -> 75,508 KiB (16.9%).
- Wide: 293.402 ms -> 133.945 ms, 2.19x; RSS 95,296 -> 76,292 KiB (19.9%).
Peak RSS is process-wide including runtime and SQLite, not heap-only. No 20x/90% claim. Official @crypto.com/facilitator-client package (documented 1.0.4) and ethers are absent from environment; no authorized local package or source found, no paid install, no live remote verify. Repeated transferWithAuthorization settlement and local budget classification are distinct semantics; comparison against official SDK remains blocked until a pinned offline SDK and comparable test fixture are available. Do not compare local throughput to network latency. Need compare local header generation/validation on equivalent inputs and separate remote end-to-end costs with authorization.

## 日本語
新規5重点項目を進め、実証明21ブロック・357経路を再検証、Cronosの署名の実暗号検証、並行予約台帳の一括化と入出力込み実測を追加した。既存のハッシュ再利用案は遅くなったため不採用。20倍・90%以上同時達成は未達。実チェーン固有データ・公式SDK・オンチェーン署名ドメイン確定・実決済は未検証であり、実装の適用範囲を超える主張をしない。

Sources: https://eips.ethereum.org/EIPS/eip-3009 ; https://github.com/crypto-org-chain/cronos-docs/blob/gitbook/cronos-x402-facilitator/api-reference.md ; https://www.npmjs.com/package/@crypto.com/facilitator-client ; https://github.com/whitechain-labs/whitechain-bootstrap/tree/d3d8a46c64de22feff0207906d383a63eb209331
