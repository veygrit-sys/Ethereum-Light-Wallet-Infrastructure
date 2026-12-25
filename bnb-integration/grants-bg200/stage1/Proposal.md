# Payment Review SDK for BNB Chain
Husky合同会社 / Veygrit Research · Grant proposal draft · 25 December 2026

## User problem
A merchant receives one public transfer while two checkouts expect the same amount at the same recipient. A matching amount and a buyer-supplied invoice ID cannot establish which order to release. A wallet integrator also has to deal with duplicate logs, stale observations, and different chain histories.

## Public deliverable
An embeddable, non-custodial open-source reconciliation library and a conformance suite for BSC and opBNB. No Veygrit account, proprietary API or token required. The core reports evidence and reasons for abstaining. The merchant retains control over fulfillment. The initial users are checkout developers and wallet teams. The project addresses developer tooling and payments in the [Wishlist](https://github.com/bnb-chain/community-contributions/blob/main/2025/2025h2.md) linked from [BNB Chain Grants](https://www.bnbchain.org/en/grants). The list is dated 2025 H2.

## Reproduce the prototype
Open BNB_Review.html offline and select English. Compare a single invoice with a shared recipient, a replay and a removal. Switch chain profile, then enter 99 or 101 in the single invoice case. With Node 24 run `node check.mjs` and `node ui.mjs`. The second script exercises the embedded script with a simulated DOM. For visual integration checks run `python browser.py` with Python Playwright and its Chromium installed. Browser execution remains unverified here.

Inputs are complete synthetic snapshots. The proposed index groups invoices by chain, token and recipient. Duplicate transaction/log positions within one chain are collapsed. Conflicting observations and removed entries cannot produce a candidate for that key. Multiple invoices per route prevent attribution even when the amounts differ. Multiple observed transfers for one unique invoice require manual review. Invalid records abort the batch. The SDK consumes no buyer name or delivery address. Token transfers remain public.

The fixed snapshot is replayable but has no trusted finality source, durable rollback, merchant-bound reference, proof verifier or real network integration. An unmatched or missing event cannot prove nonpayment. A candidate is never authority to ship. The route restriction sacrifices coverage. Measure the fraction of legitimate payments deferred on shared addresses before recommending use.

## Evidence
256 parameterized assertions cover two synthetic chain IDs, four amount scales and two lookup implementations. On 1,000 invoices and 1,000 normalized observations, all labels matched a hand-specified rule for under, exact and over across six runs. Median wall time including construction was 6.64 ms indexed and 194.88 ms linear. Same process, three runs each, shared classification code, repeated recipient normalization in the linear comparator. See checks.txt for CPU and RSS snapshots. This does not measure proof throughput, third-party performance or live latency. The previous million-row benchmark used a different ID-based matcher and cannot be extrapolated to this version.

## Alternatives and contribution
[viem](https://viem.sh/docs/actions/public/waitForTransactionReceipt) handles receipt waiting and replacement. [Request Network](https://github.com/RequestNetwork/requestNetwork) includes payment detection and invoice formats. Reuse supported capabilities. Compare matching coverage, erroneous attribution and recovery against equivalent event fixtures. The intended contribution is a portable ambiguity and replay test suite with explicit BSC and opBNB evidence states. No claim of academic novelty or faster third-party execution.

## Proposed 16-week grant · USD 50,000
All costs below are provisional founder engineering labor at USD 100/hour, subject to agreement and eligibility. 500 hours total. No pre-award prototype costs, credits or costs charged to other grants included. Maintain per-milestone timesheets and separate cost codes.
- Weeks 1–4, 100 hours, USD 10,000. Ship typed reference schema, merchant-issued reference policy and 80 distinct documented fixtures. Test collisions, expirations and reused references. No automatic allocation in ambiguous fixtures.
- Weeks 5–8, 150 hours, USD 15,000. Implement durable replay, restart and reorganization recovery. Reach 200 cumulative documented cases. Compare each restored ledger to clean replay and publish discrepancies.
- Weeks 9–12, 150 hours, USD 15,000. Add read-only BSC and opBNB adapters. Separate inclusion, finality and unknown evidence. Reach 300 cumulative documented cases. Publish per-network failure counts and comparable profiles against existing tools.
- Weeks 13–16, 100 hours, USD 10,000. Deliver versioned package, CLI, two example integrations, public documentation and a clean-room rerun report with raw measurements. Document unsupported features.

## Team and maintenance
Husky is a Japan-based founder-led company working on commerce and logistics infrastructure. One developer owns design, implementation, tests and documentation. Reduce single-maintainer risk through deterministic fixtures, release instructions and reproducible builds. Proposed MIT licensing for original code after rights and dependency review. Plan monthly issue triage for six months following release, funded separately by the maintainer, subject to confirmation. Publish a support policy and versioned compatibility table. No prior award, customer adoption or independent audit is asserted.
