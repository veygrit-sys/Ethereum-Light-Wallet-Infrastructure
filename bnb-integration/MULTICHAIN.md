# Exchange-associated chain extension — 2026-12-25 JST

One shared read-only SDK, no exchange account or trading API. Three integrations added to the existing BNB branch; no new repository, shared research fork, public disclosure or formal partnership.

| Ecosystem relationship | Network | Chain ID | Public RPC |
| --- | --- | ---: | --- |
| Coinbase / Base | Base Mainnet | 8453 | https://mainnet.base.org |
| Coinbase / Base | Base Sepolia | 84532 | https://sepolia.base.org |
| OKX / X Layer | X Layer Mainnet | 196 | https://rpc.xlayer.tech |
| OKX / X Layer | X Layer Testnet | 1952 | https://testrpc.xlayer.tech/terigon |
| Bitget strategic partner / Morph | Morph Mainnet | 2818 | https://rpc-bgw.morph.network |
| Bitget strategic partner / Morph | Morph Hoodi | 2910 | https://rpc-hoodi-bgw.morph.network |

Official parameters checked against:

- https://docs.base.org/get-started/connect-to-base
- https://web3.okx.com/ja/onchainos/dev-docs/xlayer/developer/rpc-endpoints/rpc-endpoints
- https://docs.morph.network/docs/build-on-morph/developer-resources/contracts/
- https://blog.morph.network/morphing-with-bitget/ (strategic relationship, not proof of funding or partnership with this project)

## Reproduction

```sh
sh bnb-integration/ci.sh
node bnb-integration/probe.ts base-sepolia direct --live-read-only
node bnb-integration/probe.ts xlayer-testnet direct --live-read-only
node bnb-integration/probe.ts morph-hoodi direct --live-read-only
```

All ten configured external RPCs use the same strict read-only allowlist. Ethereum and Ethereum Sepolia remain injected-transport test configurations only. Local SOCKS5 tests inspect remote hostname forwarding and fail-closed proxy rejection. They do not certify a mixnet. HTTPS, response ID, chain ID and repeated header checks do not establish consensus or trusted finality, and RPC results remain unverified.

## Research and commercialization gates

| Chain | Reuse now | Must independently verify before trust |
| --- | --- | --- |
| Base | EVM RPC, causal cover research, recovery policy | Current L1 settlement, finality, state proof and recovery fixtures |
| X Layer | EVM RPC, common SDK and proxy transport | Current settlement/finality specification and proof format |
| Morph | EVM RPC, common SDK and payment-read research | Current rollup/settlement rules, proof implementation and recovery fixtures |

Existing Ethereum and BNB goals remain authoritative. The new adapters do not implement transfers or cross-chain bridges. No address, biometrics, KYC, delivery record or identifying hash should be written to a public chain. Veygrit integration is future research: credential/permission validation in VeyID, payment observation in VeyStore, and independent audit evidence in VeyExpress. Any commercial payment/custody product requires a separate legal and security review.

Cronos, Gate Layer and Mantle are next-stage investigation candidates. Do not add private API keys, paid accounts, transaction functionality or speculative configurations. For each, require official network details, read-only tests, independent finality research, and scope/eligibility checks before grants or hackathon submission. Current additions do not certify any grant eligibility, funding, or business relationship.

## Evidence

37 local unit tests passed, 12 synthetic upstream recovery contexts passed with a pinned mock verifier, and the original benchmark was re-run. Six new live probes returned curl DNS error 6 without data. Real Nym, real proof validation, chain-specific finality and Lean remain unverified. The new receipt is separate from historical evidence.
