# Mixed ID routing in Lean 4.30

Run `LEAN=/absolute/path/to/lean sh check.sh` here. The check pins the C++ header and earlier decimal proof, compiles both Lean modules in dependency order, and checks the axiom reports.

The model treats a valid split as a byte prefix, leading zero count, significant decimal digits and byte suffix. An all-zero run has an empty significant part. `reassemble` uses the earlier decimal uniqueness result to recover the complete spelling from the shape and number. `accumulator` bounds one decimal update before the 22-bit cutoff. `byteInsert` proves that OR-ing a slot mask into a byte sets precisely that bit.

A lookup can append a shape even when the caller declines admission. A full eight-slot table keeps unseen shapes on the exact spill route. `addressStable` covers all later layouts extending the registered layout within capacity. `exactHistory` proves that the address queried after registration occurs in the prior committed address list exactly when the original ID occurs in the prior committed byte list, for every finite trace, including rejected lookups and retries.

The proof assumes a fixed, deterministic parser whose successful splits reconstruct the original bytes, and exact equality on spill keys. Byte indexing, the branch that determines eligibility, C++ compilation, memory lifetime and the separate spill implementation are outside the theorem. The header checksum identifies the reviewed version.
