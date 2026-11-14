"""Credit the explicit +200-second author approval exactly once.

Reuse gc13 approval transaction and gs13 owner wrapper; no new runner.
"""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil
D=Path(__file__).resolve().parent;R=D.parents[3]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
    old=p.read_bytes() if p.exists() else b'';raw=(json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode()
    if b'\r\n' in old:raw=raw.replace(b'\n',b'\r\n')
    if old.startswith(b'\xef\xbb\xbf'):raw=b'\xef\xbb\xbf'+raw
    tmp=p.with_name(p.name+'.gq13.tmp')
    with tmp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(tmp,p)
lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json';rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before=sha(lp);j=read(lp);al=j['production_focused_plan_20261106']['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==993 and cl['owned_seconds_remaining']==267.35 and cl['new_output_bytes_remaining']==3630439177
assert cl['comparison_layouts_remaining']==0 and j['candidate_attempts_used']==15 and not (D/'APPROVAL.json').exists()
plan=R/'ChatGPT/world_model/evidence/gs13/NEXT_ROUND_PLAN.json';p=read(plan)
for v in p['frozen_inputs']:assert sha(R/v['path'])==v['sha256']
shutil.copy2(lp,D/'before_approval_ledger.json');stamp=datetime.now(timezone.utc).isoformat()
approval=dict(author_verbatim='Approve 200 seconds',written_utc=stamp,plan_path=plan.relative_to(R).as_posix(),plan_sha256=sha(plan),
    added_owned_seconds=200,added_layouts=0,added_terrain_attempts=0,added_output_bytes=0,starting_owned_seconds=467.35,starting_output_bytes=3630439177,scientific_acceptance=False)
save(D/'APPROVAL.json',approval);cl['owned_seconds_remaining']=467.35;al['owned_seconds_total']+=200;al['owned_seconds_remaining_at_record']+=200
j['guadix_canterbury_core_approval_20261113']=approval;j['written_utc']=stamp;j['status']='GUADIX_CANTERBURY_CORE_DECISIONS_AUTHORIZED'
assert sha(lp)==before;save(lp,j)
save(D/'CONTROL.json',dict(run_id='gq13',author='Approve 200 seconds',written_utc=stamp,purpose=p['purpose'],
    reservation_owned_seconds=430,reservation_output_bytes=50000000,mandatory_test_reserve_seconds=300,
    starting_owned_seconds=467.35,starting_output_bytes=3630439177,added_owned_seconds=200,ledger_before_sha256=sha(lp),retention_before_sha256=sha(rp),
    aggregate_cpu_count=4,memory_bytes=4294967296,min_free_C_bytes=68719476736,layouts_authorized=0,terrain_attempts_authorized=0,
    jobs=[],unowned_failed_launch_seconds=0,production_manifest_sha256=sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json'),stages=p['stages']))
(D/'run_job.ps1').write_text((R/'ChatGPT/world_model/evidence/gs13/run_job.ps1').read_text(encoding='utf-8-sig').replace('evidence/gs13','evidence/gq13'),encoding='utf-8')
pointer=('**13 November author approval - Guadix/Canterbury core decisions released.** Author: "Approve 200 seconds". '
    'Credits 200 owned seconds once, starting balance 467.35 seconds and 3,630,439,177 bytes. The frozen gs13 plan reserves 430 seconds, including the 300-second local-test cap, and 50 MB from existing storage. '
    'No new elevation, terrain attempt, styled layout or automatic source admission. Approval: ChatGPT/world_model/evidence/gq13/APPROVAL.json.')
for rel in ('AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md'):
    q=R/rel;raw=q.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n';q.write_bytes(bom+pointer.encode()+nl*2+raw[len(bom):])
print(json.dumps(approval,indent=2))
