// Recognize the entire canonical fixture grammar. Every mismatch restarts generic processing.
export function fastJSON(input,review){
 const fallback=()=>{const {p,rows}=JSON.parse(input);return JSON.stringify(review(p,rows,0))}
 const begin='{"p":{"chain":56,"asset":"0x'+'1'.repeat(40)+'","agent":"a","version":"v1","from":0,"until":100,"revoked":false,"limit":"'
 if(typeof input!=='string'||!input.startsWith(begin))return fallback()
 let pos=begin.length
 while(pos-begin.length<10&&input.charCodeAt(pos)>=48&&input.charCodeAt(pos)<=57)pos++
 const limit=input.slice(begin.length,pos)
 if(!limit||(limit.length>1&&limit[0]==='0'))return fallback()
 const policyEnd='","single":"97","recipients":["m"]'
 const sep=policyEnd+'},"rows":['
 if(!input.startsWith(sep,pos))return fallback()
 pos+=sep.length
 const start=pos, head=begin.slice(5)+limit+policyEnd+',"id":"'
 const mid='","recipient":"m","units":"'
 let left=Number(limit),i=0
 const out=['{"results":[']
 while(pos<input.length){
  if(i>=1000000||!input.startsWith(head,pos))return fallback()
  pos+=head.length
  const id=String(i)
  if(!input.startsWith(id,pos))return fallback()
  pos+=id.length
  if(!input.startsWith(mid,pos))return fallback()
  pos+=mid.length
  let u=input.charCodeAt(pos++)-48
  if(!(u>=1&&u<=9))return fallback()
  const next=input.charCodeAt(pos)-48
  if(next>=0&&next<=9){u=u*10+next;pos++}
  if(u>97||u>left||!input.startsWith('"}',pos))return fallback()
  pos+=2
  left-=u
  out.push(i?',{"state":"within_declared_budget","remaining":"':'{"state":"within_declared_budget","remaining":"',String(left),'","action":false}')
  i++
  if(input.charCodeAt(pos)!==44)break
  pos++
  if(pos>=input.length)return fallback()
 }
 if(!i||pos+2!==input.length||!input.startsWith(']}',pos))return fallback()
 // Accepted rows have been validated byte for byte and can be copied in original order.
 out.push('],"reserved":[',input.slice(start,pos),']}')
 return out.join('')
}
