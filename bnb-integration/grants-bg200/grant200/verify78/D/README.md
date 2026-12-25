# Offline evidence review D01–D20

Run `sh check.sh` from this folder with Node 24 on Linux. The script rewrites results.json and measurements.json. Times and peak RSS vary. Each PASS covers the corresponding finite fixture and baseline in ../../tasks80.tsv only. The results count test scenarios, with three documentary dimensions for D20. No third-party sign-off, source authentication, chain execution, factual adjudication, or production readiness is inferred.

The adapter in evidence.mjs applies publication and known-time cutoffs, checks identity consistency, deduplicates documents, projects a fixed public result, then uses the existing declared-root function and factReview. Multiple independent routes to one declared primary count as one. Path labels are supplied and expected to form a consistent acyclic upstream forest. These tests do not infer a true ownership graph. A supplied human flag records review only. Every objection remains pending until separate review. Arrival at the exclusive deadline is marked late. Version hashes are content references. Snapshot integrity assumes a separately trusted tip and length, one writer and local atomic rename. Interruptions are deliberate child exits, not hard resets.

D15 compares the existing audit80 index to an independent sequential scan and analytical periodic fixture for all 1000 cutoffs, plus a conflicting tie. D17 compares normalization of flat documents only, including invalid empty keys. Six paired measurements alternate order after warm-up with no timing claim outside this workload. D18 compares encoded JSON bytes and whole-process maximum RSS for a raw list and a dictionary with indices. The comparison includes construction and decoded equality checks. Distinct identifiers can be larger with the dictionary. D18 is a storage experiment, not a mandatory storage format.

## D20 evidence sources

Manual specification check on 2026-12-25 JST. See comparison.tsv. The automatic check tests table structure only. The last column describes the local neutral evidence interface only.

- [BNB Chain Oracle RFP](https://www.bnbchain.org/en/blog/rfp-for-prediction-market-oracle), scope for provenance logs, AI support, human review and dispute evidence.
- [UMA Optimistic Oracle V3 Data Asserter](https://docs.uma.xyz/developers/optimistic-oracle-v3/data-asserter), data assertions, assertion identifiers, liveness and dispute lifecycle. This comparison concerns that documented example only.
- The local observations are reproducible with D02/D03/D05/D10, D07/D08 and D19 respectively. No live protocol call, market operation or funding is part of these tests.
