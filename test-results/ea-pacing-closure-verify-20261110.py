"""Verify closed receipts, retained byte identities and unchanged prior records."""
from pathlib import Path
import hashlib,json,subprocess
root=Path(__file__).resolve().parents[1]
cycle=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
closed=cycle/'continuation_session_close_20261110'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
old=read(closed/'before_close_0_repair25_approved_cycle_20261101.json')
new=read(cycle/'repair25_approved_cycle_20261101.json')
inv=read(closed/'RETENTION.json');charge=inv['new_payload_bytes']
for row in inv['files']:
    p=Path(row['path']);assert p.stat().st_size==row['bytes'] and sha(p)==row['sha256'],str(p)
assert inv['inventory_bytes']==(closed/'RETENTION.json').stat().st_size
assert sum(r['bytes'] for r in inv['files'])+inv['inventory_bytes']==charge
assert new['owners'][:385]==old['owners'] and len(new['owners'])==401
added=new['owners'][385:];used=sum(r['seconds'] for r in added)
assert all(read(Path(r['result']))['accounting']['active_processes']==0 for r in added)
assert new['candidate_attempts_used']==old['candidate_attempts_used']==7
assert abs(new['new_owned_seconds']-old['new_owned_seconds']-used)<1e-8
getclose=lambda j:j['production_focused_plan_20261106']['allowance_replacement_20261108']['close_20261109']
a=getclose(old);b=getclose(new)
assert b['owned_seconds_remaining']==round(a['owned_seconds_remaining']-used,2)
assert b['new_output_bytes_remaining']==a['new_output_bytes_remaining']-charge
assert b['comparison_layouts_used_cumulative']==93
ret=read(root/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json')
assert ret['new_payload_bytes_since_audit']==17549791423+charge
docs=['CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md']
for i,name in enumerate(docs,2):
    p=root/name;before=(closed/f'before_close_{i}_{p.name}').read_bytes()
    assert p.read_bytes().endswith(before),name
    assert before==subprocess.check_output(['git','show','HEAD:'+name],cwd=root),name
plan='ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md'
assert (root/plan).read_bytes().startswith(subprocess.check_output(['git','show','HEAD:'+plan],cwd=root))
assert (root/plan).read_bytes().count(b'\r\n')==498
scripts=root/'v3_new_world/modeling/scripts'
for name,expected in [('c1_etopo_windows_v6.py','71554fff7f1689ed91b6d43dcde11c2a0079071e61932bec9e24a90574b99676'),('c1_dem_anchors_v9.py','658f0040c54390045663dae546eab6f80dc2a092997886cf868d298c6cfd2cec')]:
    assert sha(scripts/name)==expected,name
print(json.dumps(dict(verified=True,owners=len(new['owners']),new_files=inv['new_file_count'],new_payload_bytes=charge,owned_seconds=used,remaining_seconds=b['owned_seconds_remaining'])))
