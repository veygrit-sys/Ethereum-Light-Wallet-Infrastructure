// Rust standard-library-only parity candidate; requires external Rust toolchain.
use std::{env,fs::File,io::{Read,Write}};
fn parse(s:&str)->Result<[u64;4],String>{
 if s.is_empty()||s.len()>64{return Err("budget length".into())}
 let mut a=[0u64;4];for c in s.bytes(){let d=match c{b'0'..=b'9'=>(c-b'0') as u64,b'a'..=b'f'=>(c-b'a'+10) as u64,_=>return Err("hex".into())};
 for i in (1..4).rev(){a[i]=(a[i]<<4)|(a[i-1]>>60);}a[0]=(a[0]<<4)|d;}
 Ok(a)
}
fn le(a:&[u64;4],b:&[u64;4])->bool{for i in (0..4).rev(){if a[i]!=b[i]{return a[i]<b[i]}} true}
fn sub(b:&mut[u64;4],a:&[u64;4]){let mut borrow=false;for i in 0..4{let (z,c)=b[i].overflowing_sub(a[i]);let (w,d)=z.overflowing_sub(borrow as u64);b[i]=w;borrow=c||d;}}
fn run()->Result<(),Box<dyn std::error::Error>>{
 let args:Vec<_>=env::args().collect();if args.len()!=5{return Err("args".into())}
 let width=match args[1].as_str(){"wide"=>32,"narrow"=>4,_=>return Err("mode".into())};
 let mut left=parse(&args[2])?;
 if width==4&&(left[1..].iter().any(|x|*x!=0)||left[0]>u32::MAX as u64){return Err("width".into())}
 let mut f=File::open(&args[3])?;let mut out=File::create(&args[4])?;let mut b=[0u8;65536];let mut flags=[0u8;16384];let mut n=0;
 loop{let mut got=0;while got<b.len(){let k=f.read(&mut b[got..])?;if k==0{break}got+=k}if got==0{break}if got%width!=0{return Err("truncated".into())}
 let rows=got/width;
 if width==4{let mut remain=left[0];for (i,bytes) in b[..got].chunks_exact(4).enumerate(){let a=u32::from_le_bytes(bytes.try_into().unwrap()) as u64;let ok=a<=remain;if ok{remain-=a}flags[i]=ok as u8}left[0]=remain;}
 else{for (i,bytes) in b[..got].chunks_exact(32).enumerate(){let a=[u64::from_le_bytes(bytes[0..8].try_into().unwrap()),u64::from_le_bytes(bytes[8..16].try_into().unwrap()),u64::from_le_bytes(bytes[16..24].try_into().unwrap()),u64::from_le_bytes(bytes[24..32].try_into().unwrap())];let ok=le(&a,&left);if ok{sub(&mut left,&a)}flags[i]=ok as u8}}
 out.write_all(&flags[..rows])?;n+=rows;}
 if n==0{return Err("empty".into())}out.flush()?;if let Ok(status)=std::fs::read_to_string("/proc/self/status"){for line in status.lines(){if line.starts_with("VmHWM:"){if let Some(n)=line.split_whitespace().nth(1){println!("{}",n);}break;}}}Ok(())
}
fn main(){if let Err(e)=run(){eprintln!("{}",e);std::process::exit(2)}}
