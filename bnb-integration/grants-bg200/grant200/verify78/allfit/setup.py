from pathlib import Path
import hashlib
src=Path('../performance/sample.mjs').read_bytes()
assert hashlib.sha1(b'blob '+str(len(src)).encode()+b'\0'+src).hexdigest()=='152815080dadf35574cf0297da257ba5bf789eef'
s=src.decode().replace("from './optimized.mjs'","from '../performance/optimized.mjs'").replace("import('./optimized.mjs')","import('../performance/optimized.mjs')")
s=s.replace("['upstream','local','optimized']","['upstream','local','optimized','compact','detailed']")
s=s.replace('const varied=',"const {compact,detailed}=await import('./compact.mjs')\nconst varied=")
s=s.replace('function fixture(size){',"""function fixture(size){
 let cap=0
 for(let i=0;i<(process.argv[5]==='half'?size/2:size);i++)cap+=varied?1+(i*43)%97:1""").replace("limit:String(varied?size*97:size/2),single:varied?'97':'1'","limit:String(cap),single:'97'")
s=s.replace("const verdicts=Buffer.alloc(rows.length)","if(method==='compact')return Buffer.from(compact(p,rows,0).verdicts.buffer)\n const verdicts=Buffer.alloc(rows.length)").replace("method==='optimized'?optimized:simulateQueueIndexed","method==='detailed'?detailed:method==='optimized'?optimized:simulateQueueIndexed")
s=s.replace("const warm=fixture(1000)","const warm=fixture(1000)").replace("id:String(i)","id:process.argv[6]==='opaque'?'invoice-'+i:String(i)")
Path('worker.mjs').write_text(s)
