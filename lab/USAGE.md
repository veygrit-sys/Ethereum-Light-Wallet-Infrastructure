# Offline budget SDK

For a new project with Node 24, install the supplied local tarball. There are no runtime dependencies, install scripts, private keys or RPC connections.

~~~sh
npm install --offline --ignore-scripts --no-audit --no-fund ./veygrit-offline-budget-lab-0.1.0.tgz
~~~

~~~ts
import { reserveBatch, type Entry } from '@veygrit/offline-budget-lab'
const rows: Entry[] = ['2','9','1'].map(units => ({asset:'demo',units}))
const flags = reserveBatch('demo','3',rows,'wasm')
console.log([...flags]) // 1, 0, 1
~~~

Use 'ts' (default) for compiled TypeScript or 'wasm' for the embedded WebAssembly loop. Both accept a single exact asset identifier and canonical nonnegative decimal integers from 0 through 4294967295. Each row reserves its units if they fit. Declined rows consume nothing. The result is a fresh Uint8Array, one flag per row. Zero is accepted. Invalid inputs throw. Maximum batch size is one million. Use ordinary immutable JSON records without proxies or getters. Different assets, signs, leading zeros and fractions are rejected.

classify(units, limit, engine) accepts a Uint32Array and an integer limit. WebAssembly uses little-endian memory, copies both boundaries and retains its high-water allocation. No network calls occur. The caller selects the engine. Use the TypeScript path if WebAssembly is unavailable.

This package only computes a reservation vector. It does not normalize addresses, enforce identity, scope, expiry or replay protection, process general token amounts, store balances between calls or authorize payments. Never use it as a wallet or an authorization boundary. The detailed synthetic reviewer and JSON benchmark are separate tools in the review kit.
