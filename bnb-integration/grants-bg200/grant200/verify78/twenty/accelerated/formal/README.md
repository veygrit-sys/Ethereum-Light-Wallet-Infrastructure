# Numeric suffix occupancy

Replay with `LEAN=/absolute/path/to/lean sh check.sh` from this folder.
It checks the hashes of Lean 4.30, CaDiCaL and libz3.so.4, runs the finite
and solver checks first, and verifies 11 Lean Std theorems and their
dependency traces. The accelerated algorithm is a separate experiment from
the mixed-policy arithmetic model two directories above.

The accepted-only replay index uses a common checked prefix and a
canonical nonempty decimal suffix with numeric value below 2^26. The
mathematical input gives digits as values 0 through 9 in reverse order
and appends the forward sequence to a common prefix. Multi-digit keys
cannot have a leading zero. The decimal value is injective on this
domain. Every key occupies exactly one bit in an 8 MiB table.

For any history of already classified rows, wireMembership equates
the masked nonzero test at byte k >> 3 and bit k & 7 with membership of
the full prefixed ID among accepted rows. The update theorem covers
same-byte neighbor bits, distinct bytes, and setting an already set bit.
Every byte is bounded by 255 throughout. A hold adds nothing. The model
assumes the prefix was checked and the decimal digits were correctly
decoded. Neither the C++ parser and allocation nor the classification
of these events is proved by this file.

Finite checks cover 65,536 byte update/query cases and 11,119 input
strings, including the 2^26 cutoff. Four propositional counterexamples
and four integer counterexamples are unsatisfiable. These tests do not
expand the admitted key range. Different prefixes, leading zeroes, or
out-of-range numbers require the general processing path.
