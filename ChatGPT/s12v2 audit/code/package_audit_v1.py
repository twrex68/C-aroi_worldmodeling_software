"""Snapshot consulted text/code and index retained audit artifacts. No terrain arrays copied."""
from pathlib import Path
import json,hashlib,shutil,sys,datetime
ROOT=Path(__file__).resolve().parents[3];BASE=ROOT/'ChatGPT/s12v2 audit'
FILES=['prompts/CEAROI_MASTER_PROMPT_physical.md','ChatGPT/AGENTS.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_S12_HANDOFF_2026-09-26b.md','CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md','AUTHOR_RULINGS_2026-09-25_R95_R97.md','AUTHOR_RULINGS_2026-09-29_R106.md','AUTHOR_RULINGS_2026-10-01_R107.md','ChatGPT/terrain_direction_20260926/INSTRUCTIONS.md']
FILES += ['v3_new_world/modeling/scripts/'+x for x in ['l3_mountain_lem_v32.py','l3_mountain_lem_v33.py','l3_mountain_lem_v34.py','l3_uplift_field_v20.py','l3_uplift_field_v21.py','l3_seam_grade_v3.py','l3_glacial_v2.py','l3_plains_stage_v6.py','l3_drainage_integrity_v3.py','cearoi_erosion_v4.py','cearoi_erosion_v6.py','cearoi_native_geom_v1.py','cearoi_metric_v1.py','cearoi_s12_sheet_geom_v1.py','c1_s12_rollout_v4.sh','plates_sheet_build_v3.py','plates_review_v1.py','plates_fjord_review_v1.py']]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def snapshot():
    target=BASE/'sources/snapshot_v1';target.mkdir(exist_ok=False);rows=[]
    for rel in FILES:
        p=ROOT/rel;q=target/rel;q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,q);rows.append({'path':rel,'sha256':sha(q),'bytes':q.stat().st_size})
    (BASE/'sources/source_snapshot_v1.json').write_text(json.dumps({'_meta':'Text and code snapshot during audit; concurrent production may later advance','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':rows},indent=2),encoding='utf-8')
def inventory():
    out=BASE/'ARTIFACT_MANIFEST_v1.json';assert not out.exists();rows=[]
    for p in sorted(BASE.rglob('*')):
        if p.is_file() and '__pycache__' not in p.parts:rows.append({'path':str(p.relative_to(BASE)).replace('\\','/'),'bytes':p.stat().st_size,'sha256':sha(p)})
    out.write_text(json.dumps({'_meta':'All authored reports, code, sources, figures, trial arrays and failures; excludes this manifest and disposable Python bytecode','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':rows},indent=2),encoding='utf-8');print('FILES',len(rows),'BYTES',sum(r['bytes'] for r in rows))
if __name__=='__main__':snapshot() if sys.argv[1]=='snapshot' else inventory()
