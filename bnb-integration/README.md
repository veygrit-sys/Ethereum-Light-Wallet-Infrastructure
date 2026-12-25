# BNB Chain Privacy & Light Wallet Infrastructure

[BNB Payment Evidence · 日英補足論文](../paper/bnb/) · [All-accepted benchmark](grants-bg200/grant200/verify78/allfit/)

Development bootstrap, 2026-12-25 JST. Read-only, no secrets, transactions, paid endpoints, or installation of paid services. The existing integration hub and four specialist repositories retain ownership. No new repository or duplicated upstream implementation. All five repositories are private; publication requires separate review and authorization.

## Multi-chain extension

The existing adapter now includes Base, X Layer and Morph mainnet/testnet. See [network registry, roadmap and boundaries](MULTICHAIN.md) and [extension test receipt](multichain-evidence.json). The original BNB receipt below is retained as historical evidence.

## Reproduce

Node 24.24.0 and curl; no npm dependencies, no package download. TypeScript runs using built-in stripping (not a full static type check).

```sh
sh bnb-integration/ci.sh
# Optional: provision the exact pinned recovery source in a sibling checkout:
RECOVERY_SOURCE=../Ethereum-Wallet-Recovery/wallet/recovery.mjs sh bnb-integration/ci.sh
# Explicit live read-only probes; no wallet or gas:
node bnb-integration/probe.ts bsc-testnet direct --live-read-only
NYM_SOCKS_PORT=1080 node bnb-integration/probe.ts bsc-testnet nym-socks --live-read-only
```

The manual self-hosted CI workflow is disabled unless the repository variable is deliberately enabled and an authorized runner with label bnb-offline exists. No hosted workflow was run. Local CI is usable without a runner.

## Audit / ownership

See audit-pins.json for inspected commits and blob IDs. The integration project's AGENTS.md and architecture require explicit observer models, independently trusted finalized roots, scheme-specific verification, and pinned source execution.

| Repository | Audit and next action |
| --- | --- |
| Ethereum-research | Preserve EX1000 and the main mathematical ledger; apply only proven model assumptions. |
| Ethereum-Query-Privacy | Report 6 proof map and event notes inspected. The finite model and full transport observations are distinct. New one-slot baseline is not the optimized Report 6 policy. |
| Ethereum-State-Proof-Compression | Existing proof.py contains Ethereum-specific header formatting. Reuse codec after BSC/opBNB fixture and proof-scheme validation; do not reuse Ethereum header verification as BSC consensus. |
| Ethereum-Wallet-Recovery | Existing recovery.mjs is chain-bound and verifier-injected; pin verified and executed in six synthetic contexts. No new copy committed. |
| Ethereum-Light-Wallet-Infrastructure | Additive adapter, tests and evidence here. No previous file or EX/LW counts changed. |

## Functional boundary

The registry supports BSC 56/97, opBNB 204/5611, Base 8453/84532, X Layer 196/1952 and Morph 2818/2910 (main/test); Ethereum 1 and Sepolia 11155111 are available for injected transport tests only. Public RPC endpoints follow the official network docs. No account keys or transaction APIs. An observed balance is an untrusted RPC observation only, even when chain ID and block hash agree. Never display as verified or use as a trusted root. Each network's validator/finality or settlement/output-root verification is a separate future gate; EIP-1186 proof validation and cross-chain cache keys also require independent fixtures.

Nym standalone SOCKS5 client can supply a loopback SOCKS endpoint. The transport uses SOCKS5 hostname forwarding and refuses fallback, redirects and transaction methods. Test verifies proxy receipt of target hostname and rejection of an unavailable path. It does not establish that the proxy is a Nym client. See the official developer docs; use an already available free/authorized client only. No live mixnet test, account creation, or paid subscription here.

## Results and limits

evidence.json records 11/11 SDK tests and six pinned upstream recovery mock-verifier contexts. Four public RPC attempts failed with curl DNS error 6 (a preliminary default curl attempt timed out). No blockchain data was received; no real chain performance improvement can be claimed. The benchmark enumerates 100x100 grid repeated 100 times per scenario, ten scenarios, 10 million slot evaluations. For Bernoulli rates 0.2 and 0.6 and shared idle coverage q=0.5, reductions versus always-send are 40% and 20%, one-slot TV=0.2. q=1 gives TV=0 and zero savings. The observation is only the send bit; real payload, timing, retry, address and repetition can leak information. RSS and time are local loop measurements, not network or production wallet measurements. No multi-slot guarantee.

Lean/Service.lean is a candidate Boolean invariant, not a new formally verified research theorem. The sealed Lean 4.30.0 environment was unavailable; run existing research/verification-env gate with VEYG_RESEARCH_ENV before compiling. No SAT/SMT or full upstream replay in this receipt.

## Application preparation

See SUBMISSION.md for Nym track/Grant scope and readiness gates. No application submitted. No production or public deployment. No representation of funding or eligibility.

## Official references (checked 2026-12-25)

- https://docs.bnbchain.org/bnb-smart-chain/developers/json_rpc/json-rpc-endpoint/
- https://docs.bnbchain.org/bnb-opbnb/get-started/wallet-configuration/
- https://nym.com/docs/developers
- https://www.hackquest.io/hackathons/BNB-Privacy-Hackathon
- https://www.bnbchain.org/en/grants

## Whitechain / Cronos grant research (offline)

[Prototype, reproducibility and application research matrix](whitechain-cronos/README.md).
