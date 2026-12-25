# Offline file reviewer

Run from the twenty directory on 64-bit Linux with g++ and Node installed.

```sh
work="$(mktemp -d)"
sh native/build.sh "$work/review"
node native/test.mjs "$work/review"
"$work/review" input.json "$work/result.json"
```

Use separate paths for a stable regular input file and a replaceable output in an existing private directory. Exit 0 means a complete output was closed and renamed over the target. Exit 3 means the request requires the general JavaScript path. Exit 2 means a usage, resource, or I/O error. Failed requests do not publish output. An existing target stays unchanged on failure. This is atomic replacement without fsync durability. Successful stdout contains elapsed milliseconds from before open through publication, then peak process RSS in KiB, separated by a comma. Runtime startup is outside this timer. RSS includes mapped input pages.

The reusable C++17 API in review.h is budget::run(inputView, sink). It parses the immutable view and evaluates the entire batch before emitting chunks. The sink must synchronously consume each string_view and return a bool. On sink failure discard any prior chunks. The CLI keeps them in a private staging file. The input must remain stable through the final callback. Input mappings must never be concurrently modified or truncated.

## Supported domain

The parser requires compact JSON.stringify order. The sole top-level members are p and rows. Policy fields are chain, asset, agent, version, from, until, revoked, limit, single, recipients. Row fields are chain, asset, agent, version, recipient, id, units. Strings use printable unescaped ASCII. The policy must be live at time zero with chain 56 or 204, at least one valid recipient and unsigned canonical decimal caps within uint256. Policy labels follow the existing SDK checks. Row chains and timestamps are nonnegative safe JSON integers. Unsupported syntax, policies and inputs above 512 MiB return 3. Invalid row amounts in this grammar produce policy holds. Zero and above-budget amounts produce budget holds.

A strict order by ID length then bytes proves uniqueness in the ordered path. Any failed speculation is discarded before a fresh general scan. General lookup uses 48 bounded linear probes, exact length and byte matching, and a spill set. Only admissions enter that table. Replay checks precede scope, policy and budget checks. Wide decimal arithmetic uses five base-10^16 limbs. The cache verifies exact input strings, and subtraction follows comparison. The ordered and general paths both use admitted input spans for reserved in original order. The implementation has no signing, payment or network behavior.

## Test boundary

The included test compares complete bytes with the existing detailed reviewer for 49 batches and 27,710 positions. It also checks 27 unsupported inputs and rejection of aliased input and target. Cases cover nonconsecutive and repeated IDs, admission after an earlier hold, multiple recipients, changed scopes, zero, uint256 boundaries, limb borrows, malformed strings and chunk boundaries. Results comprise 18,417 admissions and 9,293 holds. The harness checks output bytes and error behavior. It does not prove the C++ implementation, bound resource consumption on arbitrary input, or provide an independent external evaluation.
