# Same input and preallocated full output, C++ numeric pass

Use a stable ordinary little-endian BPE1 byte array and a dedicated,
writable, fixed-size Uint8Array from allocate. The public API is
packedInto(p, bytes, t, out) in slab.mjs. Never share output between active
calls. Release consumers of the previous result before the next call.
The JS frame reader validates the header and the policy. Both paths share
the JS response preparation, including a complete copy of the original
request and decision initialization in the supplied slab. The native pass
validates ascending uint32 IDs, amounts and limits, then writes an exact
safe-integer balance per item. Views are borrowed during the synchronous
call only. A failed pass triggers full JS packed review, replacing all
tentative bytes. The output is local evidence, never an authorization.

The experiment changes only the implementation import in the matched
reuse trial. The tracker path uses the same capacity and output format.
Both include frame validation and complete binary output writes, with no
JSON, input encoding, slab allocation, signing, communication, or transport
inside the timer. Each measurement checks the final bytes and all decisions
after timing. Each configuration has twelve isolated pairs. In the second
run the first method in each pair is swapped. Do not pool rounds. Peak RSS
includes construction of the fixtures and caller-owned buffers. The two
buffer fill patterns, 105 batches, 92,772 positions, and 13 invalid calls
are the same suite as reuse/tests.mjs. Native Node-API declarations target
the local 64-bit Linux build. Raw addon calls are internal only.

Run from tenfold with pinned files available, using a disposable checkout
for fresh timings. Remove the two raw files from that copy only. Without
--run, both commands just reaggregate the checked-in observations.

```sh
export TENFOLD_BUILD="$(mktemp -d)"
sh packed-native/build.sh
sh packed-native/test.sh
python3 -B packed-native/run.py --run
python3 -B packed-native/run.py --run --repeat
```
