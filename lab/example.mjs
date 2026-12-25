import {reserveBatch} from '@veygrit/offline-budget-lab'
const rows=['2','9','1'].map(units=>({asset:'demo',units}))
for(const engine of ['ts','wasm']) console.log(engine,[...reserveBatch('demo','3',rows,engine)])
