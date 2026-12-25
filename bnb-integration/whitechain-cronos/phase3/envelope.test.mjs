import {test} from 'node:test'
import assert from 'node:assert/strict'
import {spawnSync} from 'node:child_process'
import {fileURLToPath} from 'node:url'
import {verifyLocalEnvelope} from './verify-envelope.mjs'
test('x402 wire to actual local ECDSA check; signature tamper rejected; no settlement',()=>{
 const run=spawnSync('python3',[fileURLToPath(new URL('./envelope_fixture.py',import.meta.url))],{encoding:'utf8'})
 assert.equal(run.status,0,run.stderr)
 const {header,requirements,policy,domain}=JSON.parse(run.stdout)
 const ok=verifyLocalEnvelope(header,requirements,policy,100,domain)
 assert.equal(ok.verification,'signature_verified_supplied_domain_only');assert.equal(ok.action,false)
 const h=JSON.parse(Buffer.from(header,'base64').toString());h.payload.signature='0x'+'00'.repeat(65)
 assert.throws(()=>verifyLocalEnvelope(Buffer.from(JSON.stringify(h)).toString('base64'),requirements,policy,100,domain),/signature rejected/)
 assert.throws(()=>verifyLocalEnvelope(header,requirements,policy,100,{...domain,version:'2'}),/signature rejected/)
})
