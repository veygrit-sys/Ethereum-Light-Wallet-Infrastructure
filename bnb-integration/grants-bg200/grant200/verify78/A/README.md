# Payment review, offline verification

From this directory run `sh check.sh` on Linux, Python 3.12 (assertions enabled, mcp 1.29.0), Node 24.24.0. Point STAGE1_DIR to the existing reconcile.mjs, RECEIPT_DIR to the receipts.mjs and fixture.mjs directory, G150_DIR to the SDK directory and BNB_BUDGET_SOURCE to the pinned budget.ts and errors.ts directory. Use absolute directory names. compare.mjs checks all six Git blob IDs before execution. No chain, authority, signer or external communications are required.

Results count deterministic fixture comparisons and process runs, not unique proofs. 680 cases include 12 SQLite races with variable ordering tested against the two serial outcomes. A12 covers 4 requests × 3 process exits × 5 retries. SQLite derives budget, observed, canceled and deadline reasons from the active policy and the event history at each cutoff. The child exits before commit, after save or after notification. Following a switch to v2, an independent Python sweep over the event log reconstructs v1 decisions and compares them to the durable ledger and local inbox, including absent pre-commit rows. Replayed notifications must add no duplicates. A11 compares the existing Node lifecycle and budget evaluators with a separate read-only Python tool via real local MCP stdio and a third decision table. One event of each type, cancellation wins at a known cutoff, equal time with no ordering holds. Both endpoints are local. The mcp dependency can emit a settings annotation warning for lifespan. No custom lifespan is used. A19 covers the payment review surface. A16 uses the [ERC-8183 state table](https://eips.ethereum.org/EIPS/eip-8183) and locally withholds review on dispute, late delivery and expiry. No claim about permission to release real funds. A18 uses disjoint spend lines and does not sum successive states of a single invoice.

## A20 differential

The two pinned [0.6.0](https://github.com/bnb-chain/bnbagent-sdk/tree/43277a87705a3313e26db83930defa8aaf641523/typescript) and [0.6.2](https://github.com/bnb-chain/bnbagent-sdk/tree/9ccb752beeaabe699810aac748e028dac965d247/typescript) snapshots share identical budget and errors source blobs. Count the shared implementation once. In each of four token and prior-balance combinations, compare -1, 0, 1, 99, 100 and 101 against a 100-unit cap.

| Input | Official reserve | Local review |
|---|---|---|
| Negative | Reject | Hold |
| Zero | Accept | Hold |
| Positive within cap | Accept | Candidate |
| Positive over cap | Reject | Hold |

differences.json records all four zero-amount differences. This task covers normalized fixture comparison only. A numeric address identity shim substitutes for viem. External checksum processing, uncapped tokens, signing, network protocol negotiation and end-to-end x402 integration are outside these checks.
