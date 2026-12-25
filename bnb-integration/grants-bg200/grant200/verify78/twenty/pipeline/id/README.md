# Exact identifiers over a borrowed batch

The batch reader passes a canonical JSON string to `readId` after its opening quote. The helper advances past the closing quote only on success. It returns the raw content and a separate flag for the allowed length, 1 through 256 UTF-16 code units. Invalid lengths remain policy decisions. The caller must send the entire batch to the reference parser on a failed read.

## String identity

Strings may contain mixed prefixes, spaces, leading zeroes, punctuation, escaped controls or non-ASCII characters. Equality is case-sensitive and preserves Unicode normalization differences. UTF-8 must encode scalar values in the shortest form. The reader accepts the canonical escapes produced by JavaScript JSON.stringify, including a lowercase Unicode escape for a lone surrogate. Adjacent escaped high and low surrogates trigger a fallback because their canonical representation is a four-byte character. Alternative spellings such as a Unicode escape for a printable ASCII letter also trigger a fallback. Accepting both spellings without decoding would allow one logical ID to appear as two different keys.

## Membership

Use `exactid::Index ids(input, expectedRows)` in a single thread. The immutable input and **all views** passed to the index must remain alive and unchanged for the batch. An unsuccessful lookup caches a pending slot so the next insertion of the same view can avoid hashing it again. Never mutate or recycle that storage during the batch. Invoke `contains` before the decision and `add` only after acceptance. No erase operation is provided. A held ID remains available for a later attempt.

Each 64-byte bucket stores eight nonzero 16-bit tags, eight lengths and eight byte offsets into the original input. SSE2 compares all tags at once when enabled. Every matching tag still requires length and full byte equality. Two distinct strings with the same tag remain distinct. A full bucket routes new keys to a set of exact string views. As buckets never shrink, any such key always routes back to a full bucket. If an insertion spills from a non-full bucket because its view cannot be packed, a persistent flag enables spill checks for every subsequent bucket. The empty string has its own membership flag for the generic index. The payment policy excludes it.

The table has a power-of-two bucket count chosen for a target occupancy of four and capped at 524,288 buckets. At an estimate of 100,000 rows the bucket array takes 2 MiB. The cap applies only to the packed array. The overflow set can grow with the number of accepted IDs. The code makes no worst-case constant-time guarantee and assumes neither identifiers nor fingerprints are unique.

## Reproduction

Run `sh check.sh` in this directory with g++ and Node installed. The default and scalar builds must both reproduce [tests.json](tests.json). The generator uses JavaScript JSON.stringify and JavaScript string length for all single UTF-16 code units, a sample of supplementary code points, and boundary-length strings. The C++ test also covers malformed and alternative spellings, replays, retries, empty and embedded-zero keys, external storage, oversized keys, collisions and spill. It compares membership against an independent ordered set, including runs in which all IDs have the same bucket and tag or the same tag across buckets. Probe counts include repeated lookups.

The same checks ran under AddressSanitizer and UndefinedBehaviorSanitizer. Leak detection was disabled because LeakSanitizer could not operate under the host tracer. These tests exercise the index and reader independently of file throughput. The formal model does not certify the C++ parser, memory accesses or SIMD instructions.
