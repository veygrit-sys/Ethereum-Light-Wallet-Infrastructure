# Ordered review under block precomputation

Use `LEAN=/absolute/path/to/lean sh check.sh` with Lean 4.30. Eight theorems cover the abstract wide-amount review path.

The producer checks immutable scope, valid ID, recipient permission, number validity and the per-item cap. The consumer alone interrogates and changes the accepted ID set and remaining budget. `stepExact` proves the same decision and state as replay-first serial review. A valid replay overrides scope, which precedes policy and then budget. A rejected row leaves the balance, IDs and accepted history unchanged.

`released` assumes exactly-once FIFO block delivery, expressed as the flattened blocks equaling the original rows. It proves identical final state, ordered (decision, remaining balance) pairs and accepted raw bytes for every finite partition, including an empty batch. `replyCount` gives one decision per row.

This model assumes equivalent parsed rows, a fixed policy, exact ID membership, natural-number arithmetic and successful delivery. It does not verify parsing, native arithmetic, concurrency, queue release, allocation failure, malformed input, byte encoding of replies, or file I/O.
