"""Reproduce the 30-row gate comparison without changing the fixed baseline."""
from collections import Counter, defaultdict
import csv
from pathlib import Path
import sys

updates = {
    ("HACK","05"): ("PARTIAL","hack-drafts.md; preview.html; run.mjs",
                    "Await actual public URLs, release review and an eligible final submission."),
    ("GRANT","04"): ("PARTIAL","grant-draft.md",
                     "English draft exists; finish adapter evidence, license clearance and approved budget.")
}

before_counts = defaultdict(Counter)
after_counts = defaultdict(Counter)
rows = []
for line in Path(sys.argv[1]).read_text().splitlines():
    cells = [x.strip() for x in line.strip("|").split("|")]
    if len(cells)!=7 or cells[0] not in {"HACK","GRANT","PQ","MVB","BIA"}:
        continue
    program,number,kind,before,criterion,prior,parent = cells
    after,evidence,next_step=updates.get((program,number),(before,"","See fixed gate baseline and program evidence note."))
    before_counts[program][before]+=1
    after_counts[program][after]+=1
    rows.append([program,number,kind,before,after,parent,evidence,next_step])
assert len(rows)==30 and len({(v[0],v[1]) for v in rows})==30
assert all(sum(k.values())==6 for k in after_counts.values())
assert not any(c["PASS"]==6 for c in after_counts.values())
w=csv.writer(sys.stdout,delimiter="\t",lineterminator="\n")
w.writerow(["program","gate","kind","before","after","BFR","new_evidence","next"])
w.writerows(rows)
