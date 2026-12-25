import { coverSlot } from './sdk.ts';
import { performance } from 'node:perf_hooks';
import assert from 'node:assert/strict';
// Deterministic exhaustive one-slot grid, repeated for timing only.
// Two Bernoulli sources p=.2 and .6; common idle cover q.
// Observed send indicators only: TV=|p1-p2|*(1-q) for one slot.
const p = [20,60];
const out=[];
for (const q of [0,25,50,75,100]) {
  const rows=[];
  for (const rate of p) {
    let sends=0,real=0;
    const t=performance.now();
    const rss=process.memoryUsage().rss;
    for(let round=0;round<100;round++)
      for(let i=0;i<100;i++) for(let j=0;j<100;j++) {
        const r=i<rate; real+=Number(r);
        const s=coverSlot(r,q/100,j/100);
        assert.ok(!r||s); sends+=Number(s);
      }
    rows.push({rate:rate/100,slots:1000000,real,sends,skipped:1000000-sends,
      ms:performance.now()-t,rssBefore:rss,rssAfter:process.memoryUsage().rss});
  }
  const tv=Math.abs(rows[0].sends-rows[1].sends)/1e6;
  assert.ok(Math.abs(tv-0.4*(1-q/100))<1e-12);
  out.push({idleCover:q/100,oneSlotTV:tv,rows});
}
console.log(JSON.stringify({scope:'synthetic exact grid; timings are local loop timings, RSS includes Node; no network, no multi-slot guarantee',baseline:'always send',out},null,2));
