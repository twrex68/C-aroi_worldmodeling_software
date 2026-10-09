"""Preserve the two assembly documents consulted after the initial snapshot."""
from pathlib import Path
import json,shutil,hashlib,datetime
ROOT=Path(__file__).resolve().parents[3]
BASE=ROOT/'ChatGPT/s12v2 audit'
OUT=BASE/'sources/snapshot_supplement_v1'
OUT.mkdir(exist_ok=False)
rows=[]
for name in ['CEAROI_S11_TERRAIN_DETAIL_ARCHITECTURE_2026-09-24.md','CEAROI_S12_STAGE_H_PROPOSAL_2026-10-01.md']:
    p=ROOT/name;q=OUT/name;shutil.copy2(p,q)
    rows.append({'path':name,'bytes':q.stat().st_size,'sha256':hashlib.sha256(q.read_bytes()).hexdigest()})
(BASE/'sources/source_snapshot_supplement_v1.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'purpose':'Assembly/native-routing scope; R107 remains the later controlling author ruling','files':rows},indent=2),encoding='utf-8')
print('SUPPLEMENT',len(rows))
