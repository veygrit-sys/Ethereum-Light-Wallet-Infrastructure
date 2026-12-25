# Exact token reuse

Run `LEAN=/absolute/path/to/lean sh check.sh` to check nine Lean 4.30 theorems and the dependency report. The checksum identifies the reviewed C++ header.

The model allows arbitrary lookup and replacement slots, including collisions and skipped writes. It tests the complete nonempty token against the start of the remaining input. A mismatch or empty entry forces a fresh parse starting at the original byte. An overwrite preserves the cache invariant. `stepExact` covers failed parses and successful values, `cursorExact` compares the remaining bytes on success and `fresh` proves identical results over every finite sequence starting with an empty cache.

Apply the model separately to headers and amounts within one fixed policy. The deterministic parser returns consumed bytes and observable values. `Policy.sufficient` requires that every cacheable token produce the same result with any following bytes. A matching-scope header must include the complete recipient delimiter and its permission. An amount must include its closing quote and brace. Short scratch entries never enter the amount cache. This is a conditional model proof. The concrete C++ parser, split boundaries, string-view lifetimes and downstream processing are outside its scope.
