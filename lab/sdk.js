const ceiling = 0xffffffff;
function amount(s) {
    if (typeof s !== 'string' || !s.length || s.length > 10 || (s.length > 1 && s[0] === '0'))
        throw RangeError('noncanonical units');
    let n = 0;
    for (let i = 0; i < s.length; i++) {
        const digit = s.charCodeAt(i) - 48;
        if (digit < 0 || digit > 9)
            throw RangeError('invalid units');
        n = n * 10 + digit;
    }
    if (n > ceiling)
        throw RangeError('uint32 overflow');
    return n;
}
export function reserveBatch(asset, limit, rows, engine = 'ts') {
    if (typeof asset !== 'string' || !asset.length || !Array.isArray(rows) || rows.length > 1000000)
        throw TypeError('invalid batch');
    const left = amount(limit), units = new Uint32Array(rows.length);
    for (let i = 0; i < rows.length; i++) {
        const row = rows[i];
        if (row.asset !== asset)
            throw Error('different token');
        units[i] = amount(row.units);
    }
    return classify(units, left, engine);
}
let wasm;
export function classify(units, left, engine = 'ts') {
    if (!(units instanceof Uint32Array) || units.length > 1000000 || !Number.isInteger(left) || left < 0 || left > ceiling)
        throw RangeError('uint32 inputs required');
    const n = units.length;
    if (engine === 'ts') {
        const out = new Uint8Array(n);
        for (let i = 0; i < n; i++)
            if (units[i] <= left) {
                left -= units[i];
                out[i] = 1;
            }
        return out;
    }
    if (engine !== 'wasm')
        throw Error('unknown engine');
    if (!wasm)
        wasm = new WebAssembly.Instance(new WebAssembly.Module(Uint8Array.from(atob('AGFzbQEAAAABCQFgBH9/f38BfwMCAQAFAwEAAgYPAn8BQYCIBAt/AEGAiAQLByIDBm1lbW9yeQIAB3Jlc2VydmUAAAtfX2hlYXBfYmFzZQMBCr4BAbsBAQZ/AkAgAkUNACACQQFxIQQCQAJAIAJBAUcNAEEAIQUMAQsgAkF+cSEGIAAhAkEAIQUDQCABIAVqIgcgAigCACIIIANNIgk6AAAgB0EBaiACQQRqKAIAIgcgAyAIQQAgCRtrIgNNIgg6AAAgAyAHQQAgCBtrIQMgAkEIaiECIAYgBUECaiIFRw0ACwsgBEUNACABIAVqIAAgBUECdGooAgAiAiADTSIFOgAAIAMgAkEAIAUbayEDCyADCw=='), v => v.charCodeAt(0))));
    const e = wasm.exports, mem = e.memory, pos = Number(e.__heap_base), end = pos + 4 * n;
    if (end + n > mem.buffer.byteLength)
        mem.grow(Math.ceil((end + n - mem.buffer.byteLength) / 65536));
    new Uint32Array(mem.buffer, pos, n).set(units);
    e.reserve(pos, end, n, left);
    return new Uint8Array(mem.buffer, end, n).slice();
}
