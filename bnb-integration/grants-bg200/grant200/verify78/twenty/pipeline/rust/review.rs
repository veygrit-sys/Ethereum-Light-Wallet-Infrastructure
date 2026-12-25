// Resident numeric trial only. For ABI requirements see README.md.
use std::slice;

type Value = [u64; 4];

fn load(x: &[u64]) -> Value {
    [x[0], x[1], x[2], x[3]]
}

fn exceeds(a: Value, b: Value) -> bool {
    for j in (0..4).rev() {
        if a[j] != b[j] { return a[j] > b[j]; }
    }
    false
}

fn debit(left: &mut Value, amount: Value) {
    let mut borrow = false;
    for j in 0..4 {
        let (partial, under1) = left[j].overflowing_sub(amount[j]);
        let (digit, under2) = partial.overflowing_sub(u64::from(borrow));
        left[j] = digit;
        borrow = under1 || under2;
    }
}

/// # Safety
/// Caller supplies disjoint, non-null, initialized, aligned buffers of the
/// lengths below. Inputs are immutable. On status 0 discard every output.
#[no_mangle]
pub unsafe extern "C" fn review(ids: *const u8, bytes: u32, offsets: *const u32,
    amounts: *const u64, allowed: *const u8, n: u32, policy: *const u64,
    balances: *mut u64, status: *mut u8) -> i32 {
    if n == 0 || n > (1 << 20) { return 0; }
    let n = n as usize;
    let ids = unsafe { slice::from_raw_parts(ids, bytes as usize) };
    let offsets = unsafe { slice::from_raw_parts(offsets, n + 1) };
    let amounts = unsafe { slice::from_raw_parts(amounts, n * 4) };
    let allowed = unsafe { slice::from_raw_parts(allowed, n) };
    let policy = unsafe { slice::from_raw_parts(policy, 8) };
    let balances = unsafe { slice::from_raw_parts_mut(balances, n * 4) };
    let status = unsafe { slice::from_raw_parts_mut(status, n) };
    if offsets[0] != 0 || offsets[n] != bytes { return 0; }
    let size = (2 * n).next_power_of_two();
    let mut slots = vec![0u32; size];
    let mut left = load(policy);
    let limit = load(&policy[4..]);
    for i in 0..n {
        let a = offsets[i] as usize;
        let b = offsets[i + 1] as usize;
        if a >= b || b > ids.len() || b - a > 1024 || allowed[i] > 1 { return 0; }
        let key = &ids[a..b];
        let mut h = key.len() as u32;
        for &v in key {
            h = h.wrapping_mul(257).wrapping_add(u32::from(v));
        }
        let mut k = (h ^ (h >> 16)).wrapping_mul(2654435761) as usize & (size - 1);
        while slots[k] != 0 {
            let prev = (slots[k] - 1) as usize;
            let prior = &ids[offsets[prev] as usize..offsets[prev + 1] as usize];
            if prior == key { break; }
            k = (k + 1) & (size - 1);
        }
        let amount = load(&amounts[4 * i..]);
        status[i] = if slots[k] != 0 { 1 }
            else if allowed[i] == 0 { 2 }
            else if amount == [0; 4] || exceeds(amount, limit) || exceeds(amount, left) { 3 }
            else {
                debit(&mut left, amount);
                slots[k] = (i + 1) as u32;
                0
            };
        balances[4 * i..4 * i + 4].copy_from_slice(&left);
    }
    1
}
