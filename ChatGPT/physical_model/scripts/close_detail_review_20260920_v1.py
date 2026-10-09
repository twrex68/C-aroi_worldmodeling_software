"""Verify reviewed source hashes, preserve small source snapshots, check report links."""
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'ChatGPT/physical_model/outputs/reference_detail_review_20260920_01'
prior=json.loads((OUT/'engine_review_probes_v1.json').read_text(encoding='utf-8'))
snapshot=OUT/'source_snapshot'
snapshot.mkdir(exist_ok=False)
changes=[]
for relative, expected in prior['source_sha256'].items():
    path=ROOT/relative
    data=path.read_bytes()
    actual=hashlib.sha256(data).hexdigest()
    if actual!=expected: changes.append(dict(path=relative,expected=expected,actual=actual))
    dest=snapshot/relative
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_bytes(data)
reports=[ROOT/'ChatGPT/CEAROI_REFERENCE_FIRST_DETAIL_PROPOSAL_2026-09-20.md',
         ROOT/'ChatGPT/CEAROI_TERRAIN_DETAIL_COMPARISON_2026-09-20.md']
missing=[]
counts={}
for report in reports:
    body=report.read_text(encoding='utf-8')
    counts[report.name]=len(body.split())
    for target in re.findall(r'\]\(<([^>]+)>\)',body):
        path=re.sub(r':\d+$','',target)
        if not Path(path).exists(): missing.append(target)
inputs={}
for path in [ROOT/'v3_new_world/modeling/intermediates/rf1/heights_v13_20260920_v3/lp_elev_v13.json',
             ROOT/'v3_new_world/modeling/intermediates/rf1/heights_v13_20260920_v3/lp_elev_v13_aux.npz',
             *reports]:
    digest=hashlib.sha256()
    with path.open('rb') as f:
        while chunk:=f.read(8*1024*1024): digest.update(chunk)
    inputs[str(path.relative_to(ROOT))]=dict(bytes=path.stat().st_size,sha256=digest.hexdigest())
inventory=json.loads((OUT/'reference_inventory_v1.json').read_text(encoding='utf-8'))
current={p.name for p in (ROOT/'Review/3rd party Reference images').iterdir()}
expected={x['filename'] for x in inventory['images']}
record=dict(finished_utc=datetime.now(timezone.utc).isoformat(),
            reviewed_sources_changed=changes,missing_local_links=missing,
            references_added=sorted(current-expected),references_removed=sorted(expected-current),
            report_word_counts=counts,input_and_report_hashes=inputs,
            scope='Read-only production review; all new artifacts in ChatGPT; no terrain generation')
with (OUT/'review_completion_v1.json').open('x',encoding='utf-8') as f:
    json.dump(record,f,indent=2)
print(json.dumps(record,indent=2))
