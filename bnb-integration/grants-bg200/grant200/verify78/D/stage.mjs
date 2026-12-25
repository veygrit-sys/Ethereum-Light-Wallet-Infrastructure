// Fixture subprocess only.
import {publish} from './evidence.mjs'
const [path,point,encoded]=process.argv.slice(2)
publish(path,JSON.parse(encoded),stage=>{if(point===stage)process.exit(42)})
