import csv,json,sys
def read(p):return list(csv.DictReader(open(p),delimiter='\t'))
tasks=read('../tasks80.tsv');prev=read('../round1/progress.tsv')
cases=[json.loads(x) for x in open(sys.argv[1])]
assert len(tasks)==len(prev)==len(cases)==80
assert len({t['id'] for t in tasks})==80
assert {t['id'] for t in tasks}=={t['id'] for t in prev}=={'G200-'+t['id'] for t in cases}
extra={'A03':'race.py','A04':'race.py','A07':'race.py','A09':'race.py','A12':'race.py','A14':'round1/integration.mjs','A20':'sdk.jsonl','B15':'metrics.py','B16':'proof.py','B17':'metrics.py','B19':'cross.mjs','C04':'bridge.mjs','C07':'Verified.lean','C19':'cas.mjs','C20':'round1/integration.mjs','D15':'index.mjs','D18':'metrics.py','D20':'round1/spec-review.md'}
out=csv.writer(sys.stdout,delimiter='\t',lineterminator='\n')
out.writerow(['id','priority','route','original_test','evidence_or_baseline','fixture','acceptance','next','full'])
for t in sorted(tasks,key=lambda t:next(x['priority'] for x in prev if x['id']==t['id'])):
 i=t['id'][5:];p=next(x for x in prev if x['id']==t['id'])
 status=next(x['status'] for x in cases if x['id']==i)
 assert status==p['result']
 route={'B17':'TEE_DEVICE','C20':'INDEPENDENT_REPLAY'}.get(i,'OFFLINE')
 nextstep={'B17':'cold/warm attested quote vs plain','C20':'clean external replay with mismatch count','B16':'fixed external prover differential','A20':'full dependency SDK interoperability','C19':'registry and ABI fixtures','D20':'versioned dispute API comparison'}.get(i,'independent replay vs '+t['baseline'])
 out.writerow([t['id'],p['priority'],route,status,extra.get(i,'round1/check.mjs:'+i),t['fixture'],t['acceptance'],nextstep,'NO'])
