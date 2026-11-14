"""Withdraw the unnecessary minimum-test-reservation interpretation."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
D=Path(__file__).resolve().parent;R=D.parents[3]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
review=read(D/'SCIENTIFIC_REVIEW.json')
for item in review['files']:item['sha256']=sha(R/item['path'])
record=R/'ChatGPT/world_model/BOUNDED_COMPONENT_REVIEW_2026-11-14.md'
review['scientific_record_prefix_sha256']=hashlib.sha256(record.read_bytes().split(b'\nWall-clock: pending')[0]).hexdigest()
review['budget_correction']='300-second maximum is not a minimum reserve; +150 request withdrawn. Next 250-second plan fits existing balance and retains complete-suite gate.'
review['written_utc']=datetime.now(timezone.utc).isoformat()
(D/'SCIENTIFIC_REVIEW.json').write_text(json.dumps(review,indent=2)+'\n',encoding='utf-8')
attpath=R/'ChatGPT/world_model/attestations/20261114_br14_local.json';att=read(attpath)
for item in att['files']:
    p=R/item['path'];item.update(sha256=sha(p),bytes=p.stat().st_size)
att['written_utc']=review['written_utc']
attpath.write_text(json.dumps(att,indent=2)+'\n',encoding='utf-8')
