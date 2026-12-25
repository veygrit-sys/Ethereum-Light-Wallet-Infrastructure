# Optional numeric suffix index

From twenty, run the following with the same host requirements and file contract as native.

```sh
work="$(mktemp -d)"
sh accelerated/build.sh "$work/review"
node native/test.mjs "$work/review"
node accelerated/test.mjs "$work/review"
```

The build reuses the original timed file driver. It substitutes fast.h and faster::run for the review entry point. Existing native sources stay unchanged. As in the original, output is emitted only after complete validation and the driver publishes by atomic rename.

For multi-recipient policies, the new path derives a common prefix from the bytes preceding the first ID’s trailing decimal digits. The prefix may be empty. Every row must have that exact prefix and a canonical decimal suffix below 2^26. Numeric equality is then equivalent to full byte equality. The bounded bitset reserves 8 MiB of zero-initialized address space and tracks only accepted IDs. Mixed denials preserve the original reason precedence. A 512-entry decimal cache checks the full source string on each hit. Policy checks, wide subtraction, result formatting, coalesced reserved spans and 128 KiB output chunks reuse the original reviewer. Unsupported shapes restart the full native path without publishing intermediate results.

Additional tests compare all bytes against the JavaScript reviewer across 30 batches and 48,384 positions. They exercise varying prefixes, out-of-order IDs, denied-then-allowed retries, duplicate admissions, exact 256-bit amounts, the suffix limit and late failures requiring replay. Throughput and RSS depend on input and host. A late mismatch can cost an extra scan, and sparse IDs can touch the full bitset. No speedup is assumed.

## Full output trial

For the reported results, use the Node-API buffer experiment in this directory. From twenty, export BUDGET_BUILD to a dedicated, empty path, run sh accelerated/build-memory.sh and then python3 -B accelerated/compare.py to reaggregate. To measure again in a disposable copy with no existing accelerated/observations.csv, add --run "$FRAMES" with the independently generated inputs. The original SDK adapter and candidate receive equal output capacity. The three workloads with eight recipients have twelve pairs per round and two rounds. The optional suffix implementation met both targets on five of the six conditions. Combined variable amounts missed the pair-count criterion in both rounds. These timings do not include opening files or allocating the output buffer.

## File-to-file trial

The [paired file runs](files/results.csv) use the same six inputs and the same byte-for-byte reference. The timed CLI includes file open, mapped reads, staging writes, close and rename on a RAM filesystem. Each file trial uses its own SDK process and candidate process. Across both rounds, three of six median ratios reached 20x twice, none met the per-pair stability rule twice and all six met the peak RSS goal twice. All observations are included. In particular the initial sparse fixed run has a 167.27 ms C++ maximum.

From twenty run `python3 -B accelerated/files/compare.py` to check the archived results. To collect new pairs in a disposable copy use a fresh BUDGET_BUILD, run `sh accelerated/build-memory.sh` and run `python3 -B accelerated/files/compare.py --run "$FRAMES"` with no existing accelerated/files/observations.csv. Each round uses 12 pairs per condition and both complete response lengths and digests are checked after timing. Do not pool the file and memory trials.
