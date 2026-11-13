"""Record the explicitly approved source-pass extension in the existing ledger."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, os, shutil
D=Path(__file__).resolve().parent
R=D.parents[3]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,d):
    old=p.read_bytes() if p.exists() else b''
    raw=(json.dumps(d,indent=2,ensure_ascii=False)+'\n').encode()
    if b'\r\n' in old:raw=raw.replace(b'\n',b'\r\n')
    if old.startswith(b'\xef\xbb\xbf'):raw=b'\xef\xbb\xbf'+raw
    temp=p.with_name(p.name+'.sa13.tmp')
    with temp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(temp,p)
lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json'
rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before=sha(lp);j=read(lp)
al=j['production_focused_plan_20261106']['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==926 and cl['owned_seconds_remaining']==280.07 and cl['new_output_bytes_remaining']==4015744170
assert j['candidate_attempts_used']==15 and cl['comparison_layouts_used_cumulative']==191
assert al['comparison_layouts_cumulative_ceiling']==151
assert not (D/'APPROVAL.json').exists()
shutil.copy2(lp,D/'before_approval_ledger.json')
plan=R/'ChatGPT/world_model/evidence/sq13/NEXT_ROUND_PLAN.json'
approval=dict(author_verbatim='Approved',approved_request='600 additional processing seconds for the prepared 840-second source-qualification pass',
    written_utc=datetime.now(timezone.utc).isoformat(),plan_path=plan.relative_to(R).as_posix(),plan_sha256=sha(plan),
    added_owned_seconds=600,added_output_bytes=0,added_layouts=0,added_terrain_attempts=0,
    starting_owned_seconds=880.07,starting_output_bytes=4015744170,scientific_acceptance=False)
save(D/'APPROVAL.json',approval)
cl['owned_seconds_remaining']=880.07
al['owned_seconds_total']+=600;al['owned_seconds_remaining_at_record']+=600
j['source_pass_approval_20261113']=approval
j['status']='RETAINED_SOURCE_PASS_AUTHORIZED';j['written_utc']=approval['written_utc']
assert sha(lp)==before;save(lp,j)
save(D/'CONTROL.json',dict(run_id='sa13',purpose=read(plan)['scope'],author='Approved',
    reservation_owned_seconds=840,reservation_output_bytes=150000000,mandatory_test_reserve_seconds=300,
    starting_owned_seconds=880.07,starting_output_bytes=4015744170,ledger_before_sha256=sha(lp),
    retention_before_sha256=sha(rp),aggregate_cpu_count=4,min_free_C_bytes=68719476736,
    layouts_authorized=0,terrain_attempts_authorized=0,jobs=[],unowned_failed_launch_seconds=0))
wrapper=(R/'ChatGPT/world_model/evidence/sq13/run_job.ps1').read_text(encoding='utf-8-sig').replace('evidence/sq13','evidence/sa13').rstrip()+'\n'
(D/'run_job.ps1').write_text(wrapper,encoding='utf-8')
pointer=('**13 November author approval - retained-source qualification pass released.** Author: "Approved". '
    'Adds 600 processing seconds to the prepared 840-second pass for Western Cascades, Flat Tops and Canterbury. '
    'Starting balance 880.07 seconds and 4,015,744,170 bytes; 150 MB reserved from existing output allowance. '
    'No terrain attempt, layout, footprint expansion or scientific admission. Keep the 300-second full-test reservation, four CPUs, 4 GiB and disk safeguard. '
    'Approval: ChatGPT/world_model/evidence/sa13/APPROVAL.json. The prior sq13 proposal remains frozen historical evidence.')
for rel in ('AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md'):
    p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    p.write_bytes(bom+pointer.encode()+nl*2+raw[len(bom):])
print(json.dumps(approval,indent=2))
