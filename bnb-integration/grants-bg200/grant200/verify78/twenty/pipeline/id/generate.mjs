// A JSON.stringify/UTF-16 oracle. Emit a validity bit then one quoted JSON string.
const out=[]
function emit(s) {
  out.push((s.length>0 && s.length<=256 ? '1' : '0')+JSON.stringify(s))
}
for(let c=0;c<=0xffff;c++) emit(String.fromCharCode(c))
for(let c=0x10000;c<=0x10ffff;c+=257) emit(String.fromCodePoint(c))
for(const m of [0,1,2,14,15,16,17,31,32,63,64,127,128,129,254,255,256,257]){
  for(const unit of ['a','本','\u0000','"','\\','\n','\u{10000}','\u{10ffff}','\ud800','\udfff']){
    emit(unit.repeat(m))
    emit('p'.repeat(m)+unit+'xy')
    emit('\ud800'+'x'.repeat(m)+'\udfff')
  }
}
process.stdout.write(out.join('\n')+'\n')
