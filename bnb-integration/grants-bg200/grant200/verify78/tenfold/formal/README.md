# Replaying a batch from a checkpoint

From this directory run `LEAN=/absolute/path/to/bin/lean sh check.sh` offline.
The check uses Linux x86-64, Python 3 with assertions, Node.js, Lean 4.30
with Std and adjacent CaDiCaL, and libz3.so.4 version 4.13.3.0 at the path in
`precheck.py`. That script checks three executable/library SHA-256 digests.
This is a pinned reproduction environment. Rebuilding the toolchain can
change the digests. The local SDK and its four reference files must be
available in their repository locations. No deployment or RPC is involved.

1. The Python oracle explores lengths 0–5, amounts 0–4, single limits 1–4
   and budgets 0–10. It checks every split against a separately coded
   two-block implementation. Some batches contain holds. Counts overlap
   across predicates. Stopping after the first over-budget row would lose
   the next two acceptances for budget 5, single limit 10, amounts 7, 4, 1.
   CaDiCaL checks one propositional guard. Z3 checks six arithmetic
   counterexample queries. See `precheck.txt`.
2. Lean checks the nine theorem dependencies against `axioms.txt`.
   The comparison covers the entire ordered history of (admitted, remaining)
   pairs and the final balance. Positive amounts within the single limit and
   a total no greater than the budget allow a prefix scan with an arbitrary
   initial offset. A uniform batch reduces to a product, with an equivalent
   division threshold. A checkpoint may split the scan anywhere.
   The scalar append theorem remains true with holds. It requires the
   original prefix, same initial balance and same single limit. Under a
   fitting total, any strict upper bound on the budget also bounds each
   prefix sum and remaining balance.
3. `cross.mjs` checks four prior Git blob IDs before importing the code.
   It executes the Lean scalar function via stdin, checks the prior SDK
   against the new expanded and random-access results, and compares the
   projected decisions and balances against Lean. Inputs cover lengths 0–3,
   budgets 0–8, single limits 1–4, amounts 0–4, eight longer batches around
   block boundaries, and eight cases near 32, 53, 64 and 256 bits.
   The 5,632 batches count each input once across the APIs. See `cross.txt`.

The proofs assume the non-arithmetic checks, including identity and scope,
already passed. Cross-runtime cases use unique ordered IDs. Holds keep the
last balance in the Lean model. No theorem verifies JavaScript parsing,
floating-point arithmetic, the binary codec, storage, policy validation,
replay prevention, or speed. The finite checks provide implementation
evidence within their stated domains.

## End-to-end fixtures

The parent check.sh also compiles both native paths in a temporary directory
and runs bridge.mjs. Set BNB_BUDGET_SOURCE to an absolute directory holding
the two pinned upstream sources. The same Lean inputs are projected through
the fixed numeric address adapter. The harness enforces the positive and
per-item limits first (7,740 rows), then calls the upstream reserve method
8,402 times including 2,530 budget refusals. It observes spent after each
row. It compares the local conventional JS response with the JSON fast path
including fallback on all 5,632 batches, with 453 direct native scans confirmed
by the tracker hook. It also compares the encoded response with both JS and
C++ binary implementations on the 5,626 representable batches. Batches and
positions overlap the original check. The count of tracker calls excludes
the extra control pass. See bridge.txt. This is a finite implementation check.
