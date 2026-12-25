# Full JSON path

From the tenfold directory, use a private build directory. Build and test on 64-bit Linux, g++ with C++17 and Node 24. The addon declares the small Node-API C ABI subset it uses directly for a headerless offline build. Only index.mjs is the public interface.

```sh
export TENFOLD_BUILD="$(mktemp -d)"
sh native/build.sh
node native/test.mjs
```

Pass fastJson an ordinary, stable Node Buffer containing a request. It returns an independent Buffer containing the complete UTF-8 JSON response at review time zero. No wallet actions occur. The caller must keep the input unchanged throughout the synchronous call.

The specialized input has top-level keys p and rows, in that order, in compact JSON.stringify form. The wrapper parses and round-trips p and checks it using the existing detailed reviewer. It requires a single recipient and safe integer policy limits. The native scanner matches every byte of each row against a prefix generated from the validated policy (chain, asset, agent, version, recipient), then checks the exact id and units string fields, row boundaries and separators. Decimal IDs must be canonical, strictly increasing and at most 15 digits. Positive canonical units have the same digit limit and must fit both the single cap and remaining budget. The cumulative balance is exact under these bounds. A malformed row, hold, alternate representation, unsupported width, shared buffer or unsupported size returns to JSON.parse and the existing detailed reviewer. Empty batches also use that path.

The writer uses an internal balance vector, computes the exact result length, checks every output bound, and copies the validated row array contents once into reserved. It returns only the fully written buffer. The path is bounded to 256 MiB input, a policy delimiter within the first 64 KiB, and 512 MiB native output. It still allocates the full response and the temporary vector per request.

controlJson takes the same input plus the trusted upstream tracker constructor used in the all-accepted experiment. After scanning, it reconstructs each amount by successive balance differences, reserves it in the tracker and checks final spend before invoking the same writer. Fallback bypasses this hook. The control measures the extra tracker work alongside native checks. Comparison against a conventional JSON.parse and JSON.stringify harness measures the combined conversion and review cost. Neither establishes an equivalent speedup for arbitrary SDK calls. These are differential tests of an offline reviewer, without formal verification of the native parser, the ABI, or the writer.

Error precedence edge case. If a canonical policy section fails SDK validation and later row bytes also contain invalid JSON, the fast entry point can raise the policy TypeError first. Parsing the complete document before validation would raise SyntaxError. Both paths abort without a response or a reservation.
