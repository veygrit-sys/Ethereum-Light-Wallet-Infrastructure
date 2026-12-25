# Whitechain real proofs, Super Root consistency and testnet SDK (2026-12-26 JST)

Read-only queries to public Whitechain and Ethereum/Sepolia RPC endpoints, no keys, writes, spending or payment. Parent `f499f318e43fad523a4028e2c737f29ee8ebeaf0`. No claim of production readiness or independent finality. Official bootstrap pinned as in phase2. Endpoint provider assertions are not independently established consensus.

## Real state proof
- Mainnet ID 1875, block 0x3596611 (post migration). Obtained 4 predeploy account proofs and 3 storage paths (7 total), independently reconstructed header hash, checked MPT paths and exact values. Repeated same height header matches.
- Whitechain Sepolia ID 1874: historical/finalized proof requests rejected due to provider proof window. Requested proof at latest, matched its trie root to the actual header in the bounded observed interval. Block 0xfd9ed6, 1 account path verified, hash/state root cryptographically checked. Latest is NOT finalized.
- 9 negative proof/header mutation checks passed. All raw parsed RPC receipts, errors, request/response byte counts and response SHA-256 retained. No private account data.

## Ethereum L1 consistency: Super FaultDisputeGame
Actual type 5 game found for both networks, not the earlier V0-only assumption. Provider-reported finalized L1 execution header reconstructed and gameAtIndex, isGameClaimValid, status, rootClaim, l2SequenceNumber and rootClaimByChainId query bindings checked. Using OP Isthmus header withdrawalsRoot (message passer storage root), recompute V0 output root, then singleton V1 super root from timestamp, chain ID, output root. Both match actual provider-observed L1 game root claims.
- Mainnet L1 block 0x1978a77, L2 accepted output block 0x35231d9.
- Sepolia L1 block 0xbd5fba, L2 accepted output block 0xf23548.
- Accepted historical output block is not the same as the current actual proof sample. No independent Ethereum beacon sync committee finality proof and no local EVM proof of registry contract execution. Header-based historical output consistency is distinct from MPT proof at that historical height. A public RPC can lie about finalized status or call results. No finality claim beyond provider-reported accepted output and mathematically matching commitments.

## Actual proof replay benchmark
7 trials of 100 iterations, independently cold RLP cache, same real data, decode and verify, same result digest. zlib6 JSON vs shared packet. One real block per network; no generalization.
| Network | Paths | JSON compressed | Packet | Reduction | JSON median | Packet median | Speed | RSS JSON/packet KiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| mainnet | 7 | 9841 B | 8346 B | 15.19% | 1.039 ms | 0.669 ms | 1.55x | 17408/17408 |
| Sepolia | 1 | 2419 B | 2103 B | 13.06% | 0.147 ms | 0.074 ms | 1.99x | 17536/17408 |

Actual raw JSON-RPC response body total for proof queries: 22,032 / 4,363 bytes, request bodies 680 / 116 bytes. Offline packed sizes exclude headers, requests, actual network latency and packet construction; not deployed RPC savings. RSS peak includes process initialization. No 20x or 90% claim for Whitechain itself.

## SDK / developer integration
From repository root, obtain the exact phase2-input directories according to phase2 README, including blob hashes and upstream source. Node 24, Python and OpenSSL Keccak provider are required. No SDK private key or paid service required.
```sh
P=bnb-integration/whitechain-cronos/whitechain-live
node "$P/testnet-sdk.ts" "$P/receipts/testnet.json"
python3 "$P/verify.py" phase2-input "$P/receipts/mainnet.json" "$P/receipts/testnet.json"
python3 "$P/verify-super.py" phase2-input "$P/receipts/mainnet-super.json" "$P/receipts/testnet-super.json"
python3 "$P/verify-latest.py" phase2-input "$P/receipts/testnet-latest-proof.json"
python3 "$P/test.py" phase2-input "$P/receipts"
```
The testnet SDK wraps existing allowlisted read SDK and validates chain ID; direct test executed and header retrieved. Finalized proof call unavailable on testnet; latest-tag proof acquisition/binding example is in collect.py, latest-proof.py, bind-latest.py and offline verifier. Never label observed balance as independently finalized. Live read-only example explicitly opt-in: `node "$P/testnet-sdk.ts" --live`. To collect new public data, only after explicit authorization, use collect.py, super.py, latest-proof.py and bind-latest.py with a new work directory. RPC methods only read chain state; no real transactions. Raw response body hash is a receipt, not a signature or trusted provenance proof.

Official sources:
- https://docs.whitechain.io/learn/network/reference
- https://docs.whitechain.io/build/bridge/bridge-assets
- https://specs.optimism.io/fault-proof/stage-one/super-fault-dispute-game.html
- https://specs.optimism.io/fault-proof/stage-one/optimism-portal.html
- https://specs.optimism.io/protocol/isthmus/exec-engine.html
- https://eips.ethereum.org/EIPS/eip-7928

## Follow-up
Independent beacon-chain finality and proof-carrying L1 registry state/execution; exact historic L2 MPT at accepted game height; larger genuine Whitechain sample and comparable RSS; SDK production interface and deployment. These are grant deliverables, not completed claims.

Secondary-provider corroboration attempt: mainnet HTTP 403, Sepolia HTTP 404, recorded in receipts. No independent-provider match claimed.
