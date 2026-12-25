// Offline BSC asset view, BEP-702 draft. Raw is authoritative.
const wad=10n**18n, max=(1n<<256n)-1n
export function scaled(raw,m){
 if(typeof raw!=='bigint'||typeof m!=='bigint'||raw<0n||m<=0n||m>=(1n<<128n)||raw>max/m)throw RangeError('conversion')
 return raw*m/wad
}
export function projectBalance(x){
 if(x.chain!==56||x.variant!=='Asset'||x.registryActive!==true||typeof x.block!=='string'||!/^0x[0-9a-f]{64}$/.test(x.block)||x.block!==x.multiplierBlock)return {state:'hold'}
 try{
 const ui=scaled(x.raw,x.multiplier)
 return {state:'view_only',raw:String(x.raw),ui:String(ui),remainder:String(x.raw*x.multiplier%wad),verified:false,action:false}
 }catch{return {state:'hold'}}
}
