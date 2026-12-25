# Exact ID lookup and ordered output

Set `LEAN` to the absolute path of a local Lean 4.30.0 executable. In this directory run `sh check.sh` with Python 3.12 and g++ 14 or compatible tools. The script compiles the pinned [budget model](../../formal/Review.lean) in a temporary directory, imports it directly, checks all 22 theorems in [Index.lean](Index.lean) and 10 in [Hybrid.lean](Hybrid.lean), and compares the [index](axioms.txt) and [hybrid](hybrid-axioms.txt) dependency reports with freshly generated output. Only the standard Lean dependencies propext, Classical.choice and Quot.sound are admitted.

## Refinement boundary

- `labelExact` supplies injective labels for finite byte strings, including embedded zeros. The representation is for proofs. The native implementation compares the lengths and bytes of immutable views.
- `skipSpill` and `insertExact` model [the native index](../id/index.h). The empty string has its own flag. A stamp is compared before the full identity. All keys can share a bucket and stamp. Spill lookup may be skipped only when the bucket has room and no unpackable entry was put in spill while its bucket had room. The invariant is preserved under insertion. Slot order does not affect existential membership.
- `exactHistory` proves that an initially empty general index gives the previous serial ledger's event sequence, final remaining amount and membership function for any list of rows. Rows with rejected decisions leave both balance and index unchanged. `eightSlots` bounds the length of every modeled bucket. Eligibility and scope flags are supplied by the caller.
- `publishedHistory` proves that ordered groups of the modeled events preserve the serialized bytes for decisions and accepted rows. Empty groups and groups with no accepted rows are allowed. Its hypotheses are an order-preserving partition, identical per-item encoders and identical array delimiters.

## Fixed dispatch for mixed IDs

[Hybrid.lean](Hybrid.lean) imports the [suffix bitmap proofs](../../accelerated/formal/Bitmap.lean) and the exact table. After prefix selection, a batch uses one immutable function from ID labels to optional numeric keys. Multiple IDs may take the general branch. Two IDs on the numeric branch may share a numeric key only when their full labels agree. `canonicalUnique` derives this condition from a single prefix and canonical bounded decimal suffixes via the previously checked `rawExact`. `disabledUnique` handles a batch with the numeric path disabled.

`Hybrid.insertExact` establishes membership across both branches, even with interleaved keys. `Hybrid.fullHistory` covers the accepted-only state, the final membership function and the complete event trace for every list of requests. `Hybrid.publishedBytes` applies the same ordered partition hypothesis to this combined result.

The model assumes classification is stable and numeric keys in the native implementation meet the bitmap bound. It does not prove the C++ parser constructs that classifier, JSON decoding, SIMD lane selection, pointer arithmetic, OS write ordering, error recovery or generated machine code. No admission decision is an authorization to pay.

## Lockstep trace

[The trace](cross.json) covers 1,494 queries on immutable binary keys. A Python set gives the before/after answer for each operation. [Lean](Trace.lean) runs two routing functions, and [C++](trace.cpp) runs the production hash and an all-colliding hash. The cases include external views, retry, long common prefixes, NUL, UTF-8 and invalid UTF-8 bytes. Different hash functions are permitted because comparisons concern only exact membership. This executable check covers the index API, independently of the budget or file benchmarks.

## Decimal conversion

The seven theorems in [Digits.lean](Digits.lean) prove the arithmetic behind a sixteen-digit decimal word. Multiplication by 5243 with a shift by 19 gives exact division by 100 on four-digit lanes. Multiplication by 6554 with a shift by 16 gives exact division by 10 on two-digit lanes. Both products fit 32 bits. The resulting digits are in range and recover the word. Lane permutation, data movement and the leading unpadded word remain covered by differential tests. No instruction-level equivalence is claimed.
