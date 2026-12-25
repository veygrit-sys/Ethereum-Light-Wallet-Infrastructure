# Whitechain and Cronos grant evidence / 助成申請向け追加研究 (2026-12-25)

Status: reproducible offline prototype; not production, not externally audited. No live RPC, deployment, keys, signatures, payments or spending. Research applicant: independent researcher; no team size or legal eligibility assertion.

## Quick start
From the repository root on Node.js 24 (tested 24.24.0) with curl installed:

```sh
node --test bnb-integration/sdk.test.ts bnb-integration/whitechain-cronos/research.test.ts
node lab/tests.mjs
# If the separately obtained pinned upstream file is available:
node bnb-integration/recovery-check.ts /path/to/pinned/wallet/recovery.mjs
```

The recovery command checks the Git blob hash itself before import. Obtain the file from the original repository at the commit in audit-pins.json; do not vendor it. No dependency installation, credentials or external RPC are required. The SDK regression tests use local loopback SOCKS and mock transports only. See [evidence.json](evidence.json), [research.tsv](research.tsv).

## Whitechain: light wallet and trust-aware recovery
Whitechain is now an Ethereum-settled OP Stack L2, with WBT for gas. Mainnet (1875, https://rpc.whitechain.io) retains the legacy L1 chain ID; Sepolia (1874, https://rpc.testnet.whitechain.io) is separate. The existing read-only BSC/opBNB/Ethereum adapter, RPC allowlist, explicit unverified balance, and upstream recovery interface are reused. The new checkpoint adapter requires an externally trusted post-migration checkpoint and rejects discrepancies. A matching checkpoint is NOT current-state verification: an untrusted RPC can repeat a genuine checkpoint and lie about another block. No checkpoint source, EIP-1186 verification, L1 anchoring or finality protocol is implemented by the adapter. Old L1 endpoint is deliberately excluded. Observer: RPC or proxy; only synthetic host forwarding and read-only enforcement are tested, not anonymity.

Grant output: developer-ready read/recovery SDK, independently reproducible proof compression and recovery benchmark on Whitechain, then documented integration with testnet wallets. Existing Ethereum and BNB research is background, not measured Whitechain performance. The builder program looks for measurable ecosystem usage and retention; deployment alone is insufficient. Plan an opt-in SDK pilot, report real recurring users/requests without fabricated targets or sensitive addresses. Milestone A: existing research and this offline package; milestone B: trusted anchors, actual testnet proof/benchmark with approval, integration documentation and adoption reporting. No assumption that past costs can be reimbursed.

## Cronos: bounded agent-payment preflight
Crypto.com AI Agent SDK lists Cronos EVM 25 (https://evm.cronos.com) and testnet 338 (https://evm-t3.cronos.com). The read adapter and existing uint32 TS/WASM reservation kernel are reused. BNB-specific detailed review is hardcoded to 56/204; it is not relabeled as Cronos. New preflight accepts normalized canonical local fields and policy from a trusted caller, binds EVM chain ID, lowercase asset/agent/recipient, policy revision, time window and declared budgets, rejects duplicate IDs within the supplied batch and rejects out-of-range/noncanonical amounts. For other values, exact bounded uint256 BigInt fallback. Batch is ordered; rejected rows do not spend remaining budget. Every result carries action:false. A passing row is only within the declared budget, never authorized or settled. No persistent/concurrent replay protection, token balance check, authenticated authorization, signature verification, facilitator, HTTP 402 or x402 wire protocol. No asset address is represented as a real Cronos token. Cronos zkEVM is excluded. Observer: local operator seeing complete requests; no privacy claim.

Grant output: reusable preflight SDK and x402 integration adapter after protocol/security review, persistent atomic reservation ledger and testnet end-to-end flow after approval. Milestone A: existing budget research and this offline package. Milestone B: authenticated protocol binding, concurrency/idempotency, facilitator integration, public reproducibility and pilot. No promise of a grant or proven 20x speedup.

## 日本語
Whitechainでは、Ethereum/opBNBの軽量ウォレット・状態証明・復帰研究を再利用し、旧L1と現行L2のチェーンID共通という固有の問題を追加した。信頼済みチェックポイントとの一致確認、読取専用RPC、復帰時の信頼情報欠落・チェーン相違・改訂変更などを検証した。ただし、L1への証明、現在の状態証明、実RPCの対応状況、匿名性は未検証。助成後の成果物は開発者SDK、実測ベンチマーク、導入ガイドおよび検証可能な利用実績。

Cronosでは、既存TS/WASM予算カーネルを使いつつ別チェーン・別トークン・別受取先・別エージェント・失効・期限・重複ID・単発/累積上限・256ビット整数を検査する事前判定を追加した。署名検証、実際の残高・決済、永続的な二重使用防止、x402の通信仕様との互換性は未実装。助成後は認証境界、永続台帳、実テストネット・facilitator連携と再現資料を整備する。

既存研究へのリンクを保ち、新規数学定理・性能倍率・採択・商用稼働は主張しない。研究台帳は今回の統合課題専用の別IDであり、EX1000や既存研究の解決数を変更しない。

## Sources (official, consulted 2026-12-25)
- https://docs.whitechain.io/learn/network/reference
- https://docs.whitechain.io/learn/introduction
- https://whitechain.io/builders
- https://ai-agent-sdk-docs.crypto.com/resources/resources-for-developers
- https://docs.cronos.com/

## Phase 2 follow-up (2026-12-25)

[Additional research, results, and remaining live-verification gates](phase2/README.md). Historical phase 1 statuses are preserved.

## Phase 3 follow-up (2026-12-26 JST)

[Archive replay, signature verification, batched reservation and strict metrics](phase3/README.md). Earlier evidence and statuses remain historical.

## Dedicated offline execution environment (2026-12-26 JST)

[Million-row reproducible validation environment and scoped performance results](env-million/README.md). Missing toolchains and official SDK are reported, not substituted.

## Local SDK end-to-end experiment (2026-12-26 JST)

[JSON preflight, native x402 signature verification and durable concurrent reservation](sdk-integrated/README.md). Scoped offline benchmarks only; no official SDK or mainnet settlement, 20x/90% targets not met.

## Million-row streaming and repeated-authorization SDK experiment (2026-12-26 JST)

[SDK streaming research, reproducible million-row checks and measured limitations](sdk-stream/README.md). Scoped full-materialization memory reductions; repeated-signature speedups are not unique-signature or official SDK results.

## Actual Whitechain proof / Super Root experiment and unique-signature follow-up (2026-12-26 JST)

[Whitechain real state proofs, Super Root matching and testnet SDK](whitechain-live/README.md) and [one million unique digest signatures, Rust/C++ and official SDK comparison](unique-signatures/README.md). Provider-reported finality is not independently established; see exact benchmark scopes and open gates.
