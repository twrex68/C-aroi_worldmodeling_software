"""Record the new Canterbury qualification allowance, once, in the ledger."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib,json,os,shutil
D=Path(__file__).resolve().parent;R=D.parents[3]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
    old=p.read_bytes() if p.exists() else b'';raw=(json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode()
    if b'\r\n' in old:raw=raw.replace(b'\n',b'\r\n')
    if old.startswith(b'\xef\xbb\xbf'):raw=b'\xef\xbb\xbf'+raw
    temp=p.with_name(p.name+'.cq13.tmp')
    with temp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(temp,p)
lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json'
rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json';before=sha(lp);j=read(lp)
al=j['production_focused_plan_20261106']['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==942 and cl['owned_seconds_remaining']==257.79 and cl['new_output_bytes_remaining']==3912356867
assert cl['comparison_layouts_used_cumulative']==191 and cl['comparison_layouts_remaining']==0
assert al['comparison_layouts_cumulative_ceiling']==151 and j['candidate_attempts_used']==15
assert not (D/'APPROVAL.json').exists();shutil.copy2(lp,D/'before_approval_ledger.json')
plan=R/'ChatGPT/world_model/evidence/ci13/NEXT_ROUND_PLAN.json'
approval=dict(author_verbatim='Approve 600 seconds and one layout',written_utc=datetime.now(timezone.utc).isoformat(),
    plan_path=plan.relative_to(R).as_posix(),plan_sha256=sha(plan),added_owned_seconds=600,added_layouts=1,
    added_terrain_attempts=0,added_output_bytes=0,starting_owned_seconds=857.79,starting_output_bytes=3912356867,
    historical_layout_overrun=40,scientific_acceptance=False)
save(D/'APPROVAL.json',approval)
cl['owned_seconds_remaining']=857.79;al['owned_seconds_total']+=600;al['owned_seconds_remaining_at_record']+=600
al['comparison_layouts_cumulative_ceiling']+=1;cl['comparison_layouts_remaining']=1
cl['layout_note']+=' | 13 Nov author approves one Canterbury role/exclusion review, unstarted; allowance152, historical40 overrun unchanged.'
j['canterbury_qualification_approval_20261113']=approval;j['written_utc']=approval['written_utc'];j['status']='CANTERBURY_QUALIFICATION_AUTHORIZED'
assert sha(lp)==before;save(lp,j)
save(D/'CONTROL.json',dict(run_id='cq13',author=approval['author_verbatim'],purpose=read(plan)['scope'],
    reservation_owned_seconds=840,reservation_output_bytes=100000000,mandatory_test_reserve_seconds=300,
    starting_owned_seconds=857.79,starting_output_bytes=3912356867,ledger_before_sha256=sha(lp),retention_before_sha256=sha(rp),
    aggregate_cpu_count=4,memory_bytes=4294967296,min_free_C_bytes=68719476736,layouts_authorized=1,
    terrain_attempts_authorized=0,layout_permit=dict(id='canterbury_roles',state='unclaimed'),jobs=[],unowned_failed_launch_seconds=0,
    production_manifest_sha256=sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')))
wrapper=(R/'ChatGPT/world_model/evidence/ci13/run_job.ps1').read_text(encoding='utf-8-sig').replace('evidence/ci13','evidence/cq13')
(D/'run_job.ps1').write_text(wrapper,encoding='utf-8')
pointer=('**13 November author approval - Canterbury source qualification and one review released.** '
    'Author: "Approve 600 seconds and one layout". Adds 600 owned seconds and one review layout for the exact ci13 next-pass plan. '
    'Starting balance 857.79 seconds and 3,912,356,867 bytes; 840 seconds and 100 MB reserved, including the 300-second full-test cap. '
    'Layout allowance 152 with 191 previously used and the historical 40 overrun unchanged leaves one newly authorized layout. '
    'No new terrain attempt, source admission, study-window expansion or elevation acquisition. Approval: ChatGPT/world_model/evidence/cq13/APPROVAL.json.')
for rel in ('AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md'):
    p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    p.write_bytes(bom+pointer.encode()+nl*2+raw[len(bom):])
print(json.dumps(approval,indent=2))
