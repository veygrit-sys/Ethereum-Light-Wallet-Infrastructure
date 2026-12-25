# C01–C19 offline review

Run `sh check.sh` in this directory with Python 3.12 and Node 24. Output is a JSON array in results.json. The Python process generates fixtures and independent expectations, sending only the task ID and input to the JS process. Each output is compared as typed JSON. Earlier bounded tasks run in the first block. Number of cases counts comparisons, not unique mathematical claims. These tests cover synthetic fixtures only. Test adapters in evaluator.mjs use existing review primitives and supplementary logic. They are not deployed endpoints.

Set LEAN to the Lean 4.30.0 executable for five proofs about idealized arithmetic. They do not establish equivalence of all JS behavior. No paid services or chain calls.

## C19 source audit

Checked [BEP-702](https://github.com/bnb-chain/BEPs/blob/master/BEPs/BEP-702.md), Git blob 43bd8d1db4d5fbb2d46f0e97312a62ba28120d9a. `sh check.sh /path/to/BEP-702.md` also checks the Git object hash and declaration inventory. Without the source path the script verifies the previously extracted table checksum only. Both modes ran locally.

cas.tsv lists all 105 function declarations found in specification section 3. The Asset arithmetic matches two forward-conversion names on valid input. The other 103 declarations have no adapter support. No contract method is called. Factory, role, policy, pause, cap, permit, and activation semantics remain outside this adapter. We supply activation metadata and the effective multiplier. Stablecoin (fixed 6 decimals, currency method) is held by the Asset projection. Raw values remain authoritative. The 144 cases include overflow rejection, scaling bounds, incorrect variant, inactive registry, zero and rounding.

C01/C13 mock read policy uses (id, amount, date) for owner, (amount, date) for auditor, (date) for user, and empty for unknown. Eligibility cannot expand read access. For C12, publishing two exact totals with one differing member reveals that member's amount. Controls with identical or two missing members are excluded from this single-difference rule. Other combinations may also leak.
