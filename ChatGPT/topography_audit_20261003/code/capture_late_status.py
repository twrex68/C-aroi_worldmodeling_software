from pathlib import Path
import json,hashlib,datetime,shutil
OUT=Path(__file__).resolve().parents[1];ROOT=OUT.parents[1]
files=['CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md','CEAROI_CURRENT_STATE_MANIFEST.md','v3_new_world/modeling/scripts/c1_s12_medium_chain_v3.py','.claude/agents/cearoi-runner-sonnet5.md','.claude/agents/cearoi-design-opus48.md','CEAROI_PROJECT_AND_GOALS.md']
rows=[]
for f in files:
 p=ROOT/f;dst=OUT/'sources/late_status'/f;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst)
 rows.append(dict(path=f,snapshot=dst.relative_to(OUT).as_posix(),sha256=hashlib.sha256(dst.read_bytes()).hexdigest()))
audit=(OUT/'sources/late_status/CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md').read_text(encoding='utf-8-sig')
f124=audit.split('**F124',1)[1].split('## 5. Successes',1)[0]
(OUT/'evidence/F124_late_update.md').write_text('**F124'+f124,encoding='utf-8')
prior=json.loads((OUT/'evidence/source_snapshot_index.json').read_text(encoding='utf-8'))
changes=[]
for row in prior:
 p=ROOT/row['path']
 h=hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None
 if h!=row['sha256']:changes.append(dict(path=row['path'],snapshot_sha256=row['sha256'],current_sha256=h))
payload=dict(time=datetime.datetime.now().astimezone().isoformat(),files=rows,changed_since_first_snapshot=changes,
 m3_final_exists=(ROOT/'v3_new_world/modeling/intermediates/rf1/drainage_integrity_20261003_m3_ela_tarem/ela_tarem_elev_integrity.npy').exists())
(OUT/'evidence/late_status_snapshot.json').write_text(json.dumps(payload,indent=2),encoding='utf-8');print(json.dumps(payload,indent=2))
