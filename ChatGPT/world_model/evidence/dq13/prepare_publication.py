"""Administrative evidence binding and explicit staging list; no science execution."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,subprocess
D=Path(__file__).resolve().parent;R=D.parents[3]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ver=read(D/'verify_r2/out/VERIFY.json');assert ver['passed'];audit=read(D/'retention_r2/out/AUDIT.json');assert audit['completed'] and sha(R/audit['current_inventory_path'])==audit['current_inventory_sha256']
record=R/'ChatGPT/world_model/DEATH_VALLEY_SOURCE_QUALIFICATION_2026-11-13.md'
paths=[D/x for x in ('APPROVAL.json','provenance_r1/out/REPORT.json','provenance_verify_r1/out/VERIFY.json','masks_r1/out/REPORT.json','grid_r3/out/REPORT.json','verify_r2/out/VERIFY.json','image_screen_r1/out/REPORT.json','image_native_r1/out/REPORT.json','retention_r2/out/AUDIT.json')]
review=dict(written_utc=datetime.now(timezone.utc).isoformat(),decision='NATIVE_TERRAIN_AND_PARTIAL_MASKS_VERIFIED_IMAGERY_QUALIFICATION_HELD',files=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p)) for p in paths],source_admissions=0,new_layouts=0,layout_permit='unclaimed',imagery_pixels_verified=0,native_context_cells_verified=1690000,record_path=record.relative_to(R).as_posix(),scientific_record_prefix_sha256=hashlib.sha256(record.read_bytes().split(b'\nWall-clock: pending')[0]).hexdigest(),record_hash_scope='Scientific text before administrative closure.',limits=ver['limits'])
(D/'SCIENTIFIC_REVIEW.json').write_text(json.dumps(review,indent=2)+'\n')
staged=list(D.glob('*.py'))+list(D.glob('*.ps1'))+[D/'CONTROL.json',D/'APPROVAL.json',D/'SCIENTIFIC_REVIEW.json']+list(D.glob('*_owner.start.json'))+list(D.glob('*_owner.result.json'))
for pattern in ('*/out/REPORT.json','*/out/VERIFY.json','*/out/AUDIT.json','*/out/FAILURE.txt'):
 staged.extend(D.glob(pattern))
staged += [record]+[R/p for p in ('AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md','ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json')]
assert all(p.stat().st_size<2000000 for p in staged)
subprocess.run(['git','add','--',*[p.relative_to(R).as_posix() for p in staged]],cwd=R,check=True)
owners=[read(p) for p in D.glob('*_owner.result.json')];print(json.dumps(dict(staged=len(staged),owned_seconds=sum(x['elapsed_seconds'] for x in owners),closed_owners=len(owners),failed_owners=sum(x['exit_code']!=0 for x in owners),tracked_science_files=len(paths))))
