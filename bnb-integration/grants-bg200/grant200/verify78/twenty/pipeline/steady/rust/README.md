# Rust and C++ offline measurement environment

[Host probe](host.json) · [Prior C++ audit](archives.json) · [Pinned sources](inputs.sha256)

**Rust remains unmeasured.** The current Linux x86-64 executor has g++ 14.2.0. No rustc, rustc driver, native Rust standard library, gccrs front end or cached Rust distribution was found. The configured network access does not include the official Rust or Debian package distribution hosts. No download, upload, installation, external compiler or paid job was used. Only the missing-compiler path and the archived C++ checks were executable here. There are no new Rust times or new C++ timing samples in this folder.

## Run on a prepared host

Use a local, trusted x86-64 GNU/Linux toolchain with Python 3.11 or later, g++ 8 or later, a C linker, Rust 2021 (rustc 1.56 or later) and its matching standard library. Choose a clean build host with executable temporary storage. Run from this directory. The scripts use the existing benchmark sources and standard libraries only. No Cargo packages, Rustup updates or network service are needed.

```sh
sh check.sh
sh run.sh --probe
sh run.sh --run ./paired-01
sh run.sh --audit ./paired-01
```

If several toolchains are installed, set RUSTC to the absolute path of the intended compiler binary. An explicit setting takes precedence. Otherwise the script checks PATH, the installed stable Rustup toolchain directory, then matching installed native toolchains. It refuses Rustup proxy links. For an unpacked and already trusted local toolchain, keep bin and lib together and point RUSTC to its bin/rustc. Without a suitable Rust compiler, the probe and paired run return exit status 2, mark `rust_measured` false and never create the requested output directory. Build failures propagate as errors.

Before timing, the script checks the input manifest, compiler versions and host targets, standard library files and the result of compiling and loading a small Rust shared-library function. The paired command uses a new directory. It creates host.json, sparse.json and wide.json, then writes summary.json only after both receipt checks and a second toolchain probe. A host probe may report `rust_ready` true while `rust_measured` remains false. A successful paired summary and independent replay are required for reporting. Audit mode checks previously recorded output without compiling. It cannot attest who ran the experiment.

## Scope

- [Sparse suite](../../../rust/) checks four 100,000-row scenarios with typed arrays, both resident and including copies. The new audit reconstructs every output digest and compares exact acceptance counts without importing the driver.
- [Wide suite](../../rust/) checks four 100,000-row scenarios with general byte IDs, four-word uint256 balances and mixed refusals, plus 104 edge batches. The original audit regenerates the input and output digests.
- A successful paired run records 12 conditions with four warmups and 24 measured calls per language per condition, giving 576 retained samples. The ratio divides median C++ time by median Rust time for the same condition. An indexed nearest-rank p95 uses sample 23 of 24. The archive contains four sparse correctness fixtures and 96 earlier C++ samples from the wide suite.
- These benchmarks use decoded buffers. They exclude JSON, end-to-end file I/O, peak RSS and SDK processing. Their timings do not contribute to the 20× or 90% memory gates. Archived results should remain separate from fresh runs.
