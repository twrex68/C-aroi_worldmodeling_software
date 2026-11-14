"""Credit the approved si14 validation continuation once; no terrain release."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil
D=Path(__file__).resolve().parent;R=D.parents[3]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
    old=p.read_bytes() if p.exists() else b'';raw=(json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode()
    if b'\r\n' in old:raw=raw.replace(b'\n',b'\r\n')
    if old.startswith(b'\xef\xbb\xbf'):raw=b'\xef\xbb\xbf'+raw
    tmp=p.with_name(p.name+'.sv14.tmp')
    with tmp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(tmp,p)
lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json'
rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp);before=sha(lp);al=j['production_focused_plan_20261106']['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==1095 and cl['owned_seconds_remaining']==1.85 and cl['new_output_bytes_remaining']==3058216303
assert cl['comparison_layouts_used_cumulative']==195 and cl['comparison_layouts_remaining']==0 and j['candidate_attempts_used']==17
assert not (D/'APPROVAL.json').exists();shutil.copy2(lp,D/'before_approval_ledger.json')
plan=R/'ChatGPT/world_model/evidence/si14/NEXT_ROUND_PLAN.json';proposal=read(plan)
assert proposal['added_owned_seconds_requested']==proposal['total_reserved_seconds']==200
for row in proposal['jobs']:assert sha(R/row['worker'])==row['sha256']
stamp=datetime.now(timezone.utc).isoformat()
approval=dict(author_verbatim='Approved and proceed.',written_utc=stamp,plan_path=plan.relative_to(R).as_posix(),plan_sha256=sha(plan),
    added_owned_seconds=200,added_layouts=0,added_terrain_attempts=0,added_output_bytes=0,
    starting_owned_seconds=201.85,starting_output_bytes=3058216303,scientific_acceptance=False)
save(D/'APPROVAL.json',approval)
cl['owned_seconds_remaining']=201.85;al['owned_seconds_total']+=200;al['owned_seconds_remaining_at_record']+=200
j['scoped_validation_approval_20261114']=approval;j['written_utc']=stamp;j['status']='SCOPED_VALIDATION_CONTINUATION_AUTHORIZED'
assert sha(lp)==before;save(lp,j)
save(D/'CONTROL.json',dict(run_id='sv14',author=approval['author_verbatim'],written_utc=stamp,
    reservation_owned_seconds=200,reservation_output_bytes=50000000,network_bytes_cap=0,mandatory_test_reserve_seconds=180,
    starting_owned_seconds=201.85,starting_output_bytes=3058216303,ledger_before_sha256=sha(lp),retention_before_sha256=sha(rp),
    aggregate_cpu_count=4,memory_bytes=4294967296,min_free_C_bytes=68719476736,
    layouts_authorized=0,terrain_attempts_authorized=0,jobs=[],unowned_failed_launch_seconds=0,
    production_manifest_sha256=sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')))
s=(R/'ChatGPT/world_model/evidence/si14/run_job.ps1').read_text(encoding='utf-8-sig').replace('evidence/si14','evidence/sv14')
(D/'run_job.ps1').write_text(s,encoding='utf-8')
for name in ('capture_test_inputs.py','check_test_scope.py'):shutil.copy2(R/'ChatGPT/world_model/evidence/si14'/name,D/name)
pointer=('**14 November author approval - scoped integration validation continued.** Author: "Approved and proceed." '
    'Credits200 processing seconds once against the frozen si14 plan, starting at201.85 seconds and3,058,216,303 output bytes. '
    'The200-second pass allocates180 seconds to the complete local suite with retained progress, then20 seconds to the analytical memory census if tests pass. '
    'Uses50 MB existing storage; no new terrain attempt, review layout, download or full-size release. '
    'Earlier si14 timeouts remain retained. Attempts17/17 and layouts195/allowance155 remain exhausted; historical40 overrun unchanged. '
    'Approval: ChatGPT/world_model/evidence/sv14/APPROVAL.json.')
for rel in ('AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md'):
    p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b''
    nl=b'\r\n' if b'\r\n' in raw else b'\n';p.write_bytes(bom+pointer.encode()+nl*2+raw[len(bom):])
print(json.dumps(approval,indent=2))
