# BNB Payment Evidence SDK
Technical proposal · 25 December 2026 · private draft, review required

## A developer problem

An agent reserves 60 out of 100 units, retries after a timeout and later observes a transfer. Which request consumed the budget? Can two invoices use the same log? What was known when the first decision was made? The proposed SDK exposes evidence for these questions without retaining signing authority. A treasury service, billing backend or wallet developer can inspect the same records after a restart. Our immediate goal is a developer tool for BNB Smart Chain and opBNB. The project has no official affiliation with BNB Chain.

## Mixed-policy evaluation

The [research SDK and test matrix](../twenty/) cover out-of-order IDs, eight recipients, 256-bit amounts, retries and budget holds. The two native file trials cut maximum process RSS by 87.7–91.8% across ten local profiles against a Node adapter using the pinned tracker. The normal and large-amount single-recipient workloads exceeded 20× by median. No file workload met the stricter consistency test of at least 11 of 12 pairs above or at 20× in each round. Buffer tests and the optional numeric suffix index have their own measurements. There is no production latency or universal throughput guarantee. Rust comparison remains unmeasured.

## Full-output follow-up

The [local experiments](../tenfold/) and [bilingual supplement](../../../../../paper/bnb/) add two 100,000-request all-accepted trials. The specialized C++ JSON path read and wrote the same complete bytes as a standard JSON adapter around the pinned SDK reserve method. The two rounds gave 17.76–18.66× for fixed and 18.31–19.17× for variable amounts by ratio of medians. Adding reserve to the native path changed the comparison to 2.28–2.79×. A separate equal-capacity binary comparison excludes JSON. These numbers depend on the encoding, ordered IDs, single-recipient policy and offline inputs. They cannot predict service-wide latency. The historical tables below retain their original scope.

## Try the local example

From verify78, run `python3 -B pins.py` followed by `node demo.mjs` with Node 24.24.0. The example needs the pinned parent files, no key, RPC URL or account. Expected output is demo.json. No public package is available yet.

| Input in order | Result | Remaining units |
| --- | --- | ---: |
| X requests 60 | Within declared budget | 40 |
| X retries 60 | Hold for replay | 40 |
| Y requests 41 | Hold for budget | 40 |
| Z requests 40 | Within declared budget | 0 |

Separate observations then demonstrate a transfer log allocated to both X and Z, and a disputed receipt. Both are held. Run both chain identifiers independently. Every result has action=false and no finality claim.

## Interfaces and trust boundaries

1. **Policy.** The batch function optimized(policy, requests, now) consumes one stable, normalized policy. Scope comprises integer chain ID 56 or 204, token contract, agent and policy version. Amounts are unsigned base-unit decimal strings, bounded by uint256. Timestamps are nonnegative safe integers in a caller-defined consistent unit. Validity uses [from, until). A positive request cannot exceed the single cap or remaining limit. A previously accepted request ID is held on replay. Invalid inputs outside the documented JSON contract can throw. A batch alone does not persist reservations between calls.
2. **Attribution.** A log reference includes chain, transaction hash and log index. One log claimed for two invoices is ambiguous. Provider groups, policy digests and event provenance need authentication upstream. Log agreement is observation only. The separate pinned stage-one receipt adapter handles synthetic invoices. These components do not establish cross-domain identity. SQLite tests exercise local single-writer transactions and interruption recovery separately.
3. **Reason history.** A replay should preserve the observed rule version, ordering and decision. The indexed policy checks reused IDs first. A full scan can reject a conflicting scope first. Our release must standardize precedence and document migrations. Revisions carry effective and knowledge times. Shared upstream links count once. The human reviewer retains authority.
4. **Optional evidence.** Fixed-model proof checks and quote metadata have different result types. The unsigned 8-bit model rounds 3x/4 to nearest with ties up. A batch proof tests the arithmetic relation with an ephemeral setup. It does not identify the actual originating request. No hardware claim is made. Asset views use the same block for raw units and multiplier, with floor division by 10^18. Two formula mappings are tested from a 105-declaration BEP-702 inventory. There is no complete contract binding. Unknown asset features require review.

## Evidence and prior art

The public [BNB Agent SDK reserve source](https://github.com/bnb-chain/bnbagent-sdk/blob/9ccb752beeaabe699810aac748e028dac965d247/typescript/src/x402/budget.ts) already provides budget tracking. This proposal adds a separate, read-only way to reconcile declared policy, request history and conflicting evidence across services. It does not claim that the entire upstream SDK lacks every function tested here. The two inspected snapshots share the budget and error blobs. See A/README.md and performance/README.md one level above this folder. The comparison replaces address normalization with a numeric fixture. Four out of 24 edge comparisons differ intentionally on zero. The other twenty agree. Zero-value requests remain on hold locally.

| Batch | Upstream reserve median / p95 ms | Previous local median / p95 ms | Optimized median / p95 ms |
| --- | ---: | ---: | ---: |
| 1,000 | 2.298 / 3.173 | 3.411 / 10.019 | 0.732 / 4.271 |
| 100,000 | 191.065 / 288.805 | 294.174 / 486.124 | 47.880 / 135.231 |

Measured on Node 24.24.0, Linux x64, AMD EPYC 9V74. Twelve repeats per size and implementation across 72 fresh processes. Each unique ID asks for one unit using a single fixed address, and half the requests exhaust the limit. The cache benefits from repeated amounts. Upstream uses exceptions on budget exhaustion. No RPC, checksum, persistence, or signing overhead is included. Peak RSS for the larger batch was 110,968 / 155,388 / 102,252 KiB respectively. The smaller workload's optimized p95 was worse than upstream. The p95 here is the largest of twelve values. The 1,212,000 repeated decision positions agreed with the prefix oracle. In mixed tests 39,229 results matched the prior indexed implementation, while 6,103 explanations differed from the alternate scan among 39,212 comparisons. No accept/hold discrepancy occurred in those scan comparisons. These runs do not estimate production speed or application adoption.

## Validation and scope

See the adjacent private ledger, instructions and raw measurements. Each accepted row is limited to its original test contract. D20 is a documented feature comparison. Proof logs cover arithmetic models only. Remaining release work includes input authentication, proof of application-specific binding, agreed finality policies for both chains, robustness under multi-host failures, canonical reason codes, license clearance and independent reproduction. No mainnet, testnet, TEE, external customer or external audit result is claimed.

## Delivery

The requested USD 200,000 funds future packaging, integration and release engineering over 18 months. The milestone schedule is in milestones.tsv. Current experiments are prior work. We intend to release the reusable components and fixtures under an approved open-source license after a rights review. Publishing, outside testing, hardware access and pilot agreements each require separate authorization. A reviewable external URL is still needed before filing.

## Control with changing amounts

The full-accept control cycles through amounts 1 to 97 in a deterministic permutation. Both the amount distribution and rejection rate change. Median / p95 milliseconds from twelve fresh-process triplets per size are shown below. This control reverses the upstream comparison. It is important for an operator whose requests usually fit.

| Batch | Upstream | Previous local | Optimized |
| --- | ---: | ---: | ---: |
| 1,000 | 0.345 / 0.699 | 4.924 / 10.985 | 2.290 / 2.869 |
| 100,000 | 11.869 / 24.488 | 224.521 / 527.846 | 60.655 / 166.101 |

At 100,000 requests peak RSS was 92,092 / 161,128 / 114,864 KiB. All 1,212,000 control positions agreed. The upstream method was about 5.11 times faster on the large control. The optimized method improved on the previous local implementation in both scenarios. A developer evaluating deployment should rerun with their rejection rate, amount distribution and recovery requirements.

## Evidence inventory

The original 80-row plan is versioned separately. Across 78 completed offline criteria, 5,686 check entries include manual documentation comparisons, repeated inputs and different dimensions of the same scenario. A covers 680 entries, B 1,160, C 2,156 and D 1,690. The remaining two items require a hardware measurement and independent replay. The nine additional Lean results in this package do not prove the complete SDK. The separate snarkjs v0.7.5 smoke test used three small batches. Only an arithmetic relation with public outputs was tested. The earlier experimental table proof has different disclosure and setup assumptions.

## Primary references

- [Grant application and review](https://www.bnbchain.org/en/grants)
- [Wishlist linked by the application page, 2025 H2](https://github.com/bnb-chain/community-contributions/blob/main/2025/2025h2.md)
- [BEP-702](https://github.com/bnb-chain/BEPs/blob/master/BEPs/BEP-702.md)
- [snarkjs 0.7.5](https://github.com/iden3/snarkjs/tree/v0.7.5)
- [ERC-8183](https://eips.ethereum.org/EIPS/eip-8183)

Review copy only. The reader must have an approved evidence package before any application relies on this document.
