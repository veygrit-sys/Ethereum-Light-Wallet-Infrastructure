// Foreign buffers must be aligned, sized, initialized, disjoint and non-null.
// Caller restricts n and both scalar inputs to their declared widths.
#[no_mangle]
pub unsafe extern "C" fn review(ids:*const u32,a:*const u32,n:u32,mut cap:u64,single:u32,fixed:u32,rem:*mut u64,ok:*mut u8)->i32{
    if fixed>single {return 0}
    if n==0 {return 1}
    let len=n as usize;
    let ids=unsafe{std::slice::from_raw_parts(ids,len)};
    let a=unsafe{std::slice::from_raw_parts(a,len)};
    let rem=unsafe{std::slice::from_raw_parts_mut(rem,len)};
    let ok=unsafe{std::slice::from_raw_parts_mut(ok,len)};
    if ids.windows(2).any(|p| p[0]>=p[1]) {return 0}
    let mut total=0u64;
    for &v in a {
        if v==0 || v>single || (fixed!=0 && v!=fixed) {return 0}
        total+=u64::from(v);
    }
    if fixed!=0 {
        let k=(cap/u64::from(fixed)).min(u64::from(n));
        for i in 0..len {
            ok[i]=((i as u64)<k) as u8;
            rem[i]=cap-u64::from(fixed)*((i as u64)+1).min(k);
        }
    } else {
        let fits=total<=cap;
        for i in 0..len {
            let amount=u64::from(a[i]);
            let accept=fits || amount<=cap;
            ok[i]=accept as u8;
            if accept {cap-=amount;}
            rem[i]=cap;
        }
    }
    1
}
