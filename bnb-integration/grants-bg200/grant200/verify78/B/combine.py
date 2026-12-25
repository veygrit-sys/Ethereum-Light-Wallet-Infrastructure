import json
R=json.load(open('metadata.json'))
P=json.load(open('costs.json'))
S=json.load(open('snark/measured.json'))
assert len(P['records'])==8
for k in ('plain','prove','verify'):
 assert P['summary'][k]['median_us']>0 and P['summary'][k]['peak_KiB']>0
assert [s['n'] for s in S['rows']]==[1,2,4]
for s in S['rows']:
 assert s['malformedOutputRejections']==4 and s['valid'] and s['invalidWitnessRejected'] and s['invalidPublicOutputRejected']
 assert min(s['proveMs'],s['verifyMs'],s['proofJsonBytes'])>0
R.extend([dict(id='B15',status='PASS',cases=8,method='Fixed unsigned integer model vs separate proof phases, costs.json',limit='Experimental finite-table model; peak RSS includes interpreter.'),dict(id='B16',status='PASS',cases=21,method='snarkjs v0.7.5 Groth16; three batches, valid and negative checks',limit='Ephemeral test setup, public outputs and no input authentication. See snark/README.md')])
assert len(R)==19
json.dump(R,open('results.json','w'),indent=2)
