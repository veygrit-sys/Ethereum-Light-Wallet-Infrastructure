/** One token, immutable JSON data, nonnegative integer units. Does not authorize transfers. */
export interface Entry {
    asset: string;
    units: string;
}
export type Engine = "ts" | "wasm";
export declare function reserveBatch(asset: string, limit: string, rows: readonly Entry[], engine?: Engine): Uint8Array;
export declare function classify(units: Uint32Array, left: number, engine?: Engine): Uint8Array;
