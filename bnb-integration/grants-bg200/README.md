# Payment Reconciliation SDK for BNB Chain
Technical proposal and offline prototype, 25 December 2026. Designed for merchants and wallet developers. No affiliation or grant award implied.

## What an integration can trust
The caller supplies an authoritative invoice list and already normalized observations. A supplied invoice ID is a routing hint and is not authenticated by this prototype. An observed event with matching chain (56 or 204), token contract, recipient and positive integer amount can become a candidate once per invoice and chain/transaction/log index in a single process. This key is only stable in a fixed history. Replayed observations, conflicting assignments, pending events, removals, underpayment and overpayment require different handling. Removal quarantines the key and calls for review. It does not reverse prior allocations. There is no automatic shipment, custody or signing.

Example: two customers each owe 100 units. One log arrives twice. A second attempt to assign it to another invoice returns conflict. The first assignment may still be wrong. Require a merchant-bound reference before accepting an assignment in production. This is the first design gap to close.

No RPC, finality verification, proof validation, durable storage, native token support or production readiness is claimed. Account state alone cannot establish the attribution of a payment. Future adapters must distinguish a provider observation, canonical inclusion evidence and network-specific finality. Missing evidence must leave settlement undecided. No shipping details belong on-chain. Public token transfers remain public.

## Reproduce
Node 24.24.0, Linux, no package installation. Inspect sdk.ts, then run node test.mjs. For each mode in map sorted sorted map map sorted run node --max-old-space-size=3072 bench.mjs MODE (replace MODE). See results.jsonl. TypeScript executed with Node native stripping, no static type-check claimed.

One million synthetic invoices, one observation each in deterministic permuted order. 900,000 matching candidates and 100,000 short payments checked individually against expected labels per run. Median processing time 6093 vs 9989 ms (39.0% lower), median construction 1172 vs 1234 ms. Median process peak RSS 705356 vs 692268 KiB (1.9% higher). Includes event generation and validation in processing. Both constructors use a temporary Map for duplicate detection. RSS includes fixtures and runtime. Three fresh processes per mode on a shared host, no confidence interval. This compares two in-house indexes only. No speed claim over a third-party product or on-chain confirmation. Thirty assertions separately cover edge cases in both modes.

## Proposed delivery, USD 50,000 over 16 weeks
1. Weeks 1–4, $10k. Publish schema, merchant reference contract, chain profiles and 80 offline fixtures. Record limitations by chain.
2. Weeks 5–8, $15k. Implement durable replay, rollback and attribution checks. Deliver 200 cumulative tests including restart and branch changes.
3. Weeks 9–12, $15k. Build read-only BSC and opBNB adapters, explicit evidence levels and 300 cumulative tests. Evaluate against recorded fixtures. Provide comparable feature matrix for viem and Request Network. Report gaps and regressions.
4. Weeks 13–16, $10k. Release reviewed open-source package, CLI, merchant demo, English integration guide and reproducible benchmark suite with independent reproduction instructions.

Budget covers engineering, test development, documentation and release work for each milestone. Proposed after award and subject to publication clearance. No fees for token issuance or operating funds for trading. AI and compression experiments are outside the funded critical path.
