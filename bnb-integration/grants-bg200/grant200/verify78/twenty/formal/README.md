# Mixed batch review and arbitrary-width subtraction

Run `LEAN=/absolute/path/to/lean sh check.sh` from this directory. The replay
checks the Lean 4.30, CaDiCaL and Z3 binaries by SHA-256, runs the finite and
solver counterexample checks, compiles two Lean files with Std, audits the
19 theorem dependency reports and runs the cross-runtime tests. It compiles
the sibling native source into a temporary directory unless REVIEW already
names a compatible executable. Use a local C++17 compiler, Node 24, Python 3
with assertions enabled, and the pinned Linux x86-64 tools. No network calls
or payments are made.

## What was proved

[Review.lean](Review.lean) describes an offline batch under a stable, valid
policy and fixed time. Each request carries an identity, recipient, arbitrary
natural amount, scope check and field validity flag. The inputs for both
labels can be any injective natural-number encoding. The proof imposes no
monotonicity or density requirement. Validity flags represent checks performed
upstream of the model.

The list specification stores cumulative spend and accepted IDs. The indexed
model stores remaining capacity and an ID membership function. It checks
positive amounts against the smaller of the per-item ceiling and remaining
capacity. Both check accepted IDs before scope, policy and budget. An earlier
hold leaves the ID available. Theorem fullHistory proves equal input rows,
decision tags, all remaining amounts and the final indexed state for any
ordered list, given initial spending within the cap. Theorem resume allows
the prefix ledger to be converted to the indexed state for later processing.
The prefix and policy must be unchanged. No new accepted duplicate can occur
if the initial accepted list contains no duplicates. The per-step bound is
parametric in bit width and applies to the mathematical accepted state.

[Borrow.lean](Borrow.lean) uses aligned least-significant-first limb lists and
a one-bit incoming borrow. Each lower limb emits a bounded digit and a
single borrow. Conservation holds for arbitrary list lengths and bases.
When the subtrahend including incoming borrow fits, the final borrow is zero
and the result represents the exact natural difference. Decimal digits
and wider limbs are instances. Neither parsing nor machine arithmetic is
represented as verified instructions.

## Evidence boundaries

- [precheck.txt](precheck.txt) records 44,325 ledgers through length three
  and 173,895 splits. An independent digit check covers 151,266 two-limb
  pairs with incoming borrow, using bases 2, 3, 10 and 16. Four SAT checks
  exercise admission and ID retention. Eleven SMT queries cover accounting,
  widths and one-digit subtraction.
- [cross.txt](cross.txt) compares execution of the Lean indexed model with
  the pinned tenfold JS detailed path. For each batch, C++ writes a file
  checked byte-for-byte against JS. There are 494 batches and 3,489 positions,
  including scope mismatch, disallowed recipients, noncanonical amounts,
  duplicate IDs, 32–256-bit limits and decimal borrow chains through
  10^77. The allowed recipient labels 2 and 9 denote m and x. Label 1
  denotes a disallowed recipient. All decision codes and remaining amounts
  are checked in order. Held rows retain the previous balance in the model.
  The test also checks the accepted-row projection and final balance.
- Coverage overlaps between tests. These are finite runtime checks. They do
  not verify the C++ parser, the concrete index or equality of machine code
  with Lean, policy authenticity, concurrency, external chain state or timing.
  This standalone Std test does not certify the full sealed Mathlib project.

Run python3 -B limbs.py from this directory to recheck the unsigned digit
update in native/wide.h. Z3 checks the intermediate wrap at 64 bits and the
base 10^16 correction, assuming valid digits and one incoming borrow bit.
A separate compiled check compares 71,609 ordered pairs of uint256 inputs
with Python integers, including refused updates that must leave the
balance unchanged. See limbs.txt. These checks do not verify compiler output.
