import vm from 'node:vm'
import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const elements={},document={getElementById:id=>elements[id]??={selectedIndex:0,replaceChildren(...items){this.items=items}}}
document.getElementById('amount').value='100'
vm.runInNewContext(readFileSync('BNB_Review.html','utf8').split('<script>')[1].split('</script>')[0],{document,Option:class{}})
for(let lang=0;lang<2;lang++){
 for(const chain of ['56','204']){
 elements.chain.value=chain
 for(const [i,state] of ['candidate','ambiguous','candidate · duplicate','removed · removed','unmatched','unmatched','multiple · multiple','pending','conflict · conflict'].entries()){
 elements.scenario.selectedIndex=i;document.oninput();assert.equal(elements.data.textContent,state)
 }}
 elements.lang.onclick()
}
elements.scenario.selectedIndex=0
for(const [v,state] of [['99','under'],['101','over'],['0','invalid']]){
 elements.amount.value=v;document.oninput();assert.equal(elements.data.textContent,state)
}
console.log('39 DOM stub checks passed')
