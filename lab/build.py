from pathlib import Path
import base64,hashlib,json,subprocess,sys
D=Path(__file__).resolve().parent
R=D.parent/'reviewer'
sys.path.insert(0,str(R))
from run import check
P=D.parent/'paper/proofs'
pins={"panel.json.gz":"66b2d99c77bb1e1f9c3e54ff822621a3daf73733","expected-full.json":"ff79ca21644b666b0c0ebcecb943dfe538821468","verify.mjs":"3791072109355f8066f6a22fb41a5f7239d3021a","vector.json":"33c6b98dc936fda5d5577f5af67ecc1544e6fd9f"}
for f,h in pins.items():check(P/f,h)
check(R/'index.html','294638089bff000985695279ab1fbb84f5b93eda')
assert hashlib.sha256((D/'sha3.min.js').read_bytes()).hexdigest()=='4e4a9ada372ce346ec6e7b0af652a52555288dfbbcb48ba3cc5e66cfa36c048f'
result=json.loads(subprocess.check_output(['node',P/'verify.mjs','--full']))
assert result==json.loads((P/'expected-full.json').read_text())
print(result['status'],result['heliosMatches'],'fields')
def read(f):return (D/f).read_text()
html=(R/'index.html').read_text().replace("script-src 'unsafe-inline'","script-src 'unsafe-inline' 'wasm-unsafe-eval'").replace('SDK comparison</button>','Prior SDK run</button>').replace('Ethereum proofs</button>','Proof costs</button>').replace('Evidence</button>','Sources</button>')
html=html.replace('<nav>','<nav>').replace('</nav>','<button>Reserve speed</button><button>State recovery</button><button>RPC privacy</button></nav>').replace('<footer>',read('views.html')+'<footer>').replace('overflow:auto;gap:20px','overflow:auto;flex-wrap:wrap;gap:0 20px')
html=html.replace('Local execution','Detailed decisions').replace('See SDK comparison','See Prior SDK run').replace('The candidate lost','In this earlier run the detailed candidate lost').replace('Review budget decisions, compare SDK timings and explore proof sizes.', 'Compare batch decisions, recover Ethereum proofs and test traffic privacy.')
source=(P/'verify.mjs').read_text()
js=read('proof.js').replace('/*VERIFIER*/',source[source.index('function bytes'):source.index('const batch =')]).replace('PANEL_BYTES',base64.b64encode((P/'panel.json.gz').read_bytes()).decode())
from audit import datasets
trials=datasets()
code='/*\n'+read('SHA3-LICENSE.txt')+'*/\n'+read('sha3.min.js')+'\n;(()=>{\n'+read('sdk.js').replace('export function','function')+'\n'+js+'\n'+read('privacy.js')+'\nconst sets='+json.dumps(trials,separators=(',',':'))+'\n'+read('views.js')+'\n})()'
assert '</script' not in code.lower()
(D/'index.html').write_text(html.replace('</script></html>','</script><script>'+code+'</script></html>'))
assert 'PANEL_BYTES' not in code and code in (D/'index.html').read_text()
