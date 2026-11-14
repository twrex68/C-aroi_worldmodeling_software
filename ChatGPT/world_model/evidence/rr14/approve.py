"""Release the approved exact v143 comparison using existing owner machinery."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil
D=Path(__file__).resolve().parent;R=D.parents[3]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
    old=p.read_bytes() if p.exists() else b'';raw=(json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode()
    if b'\r\n' in old:raw=raw.replace(b'\n',b'\r\n')
    if old.startswith(b'\xef\xbb\xbf'):raw=b'\xef\xbb\xbf'+raw
    tmp=p.with_name(p.name+'.rr14.tmp')
    with tmp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(tmp,p)
lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json';rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp);before=sha(lp);al=j['production_focused_plan_20261106']['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==1087 and cl['owned_seconds_remaining']==152.36 and cl['new_output_bytes_remaining']==3076127736
assert j['candidate_attempts_used']==j['candidate_attempts_max']==16
assert cl['comparison_layouts_used_cumulative']==194 and cl['comparison_layouts_remaining']==0 and al['comparison_layouts_cumulative_ceiling']==154
assert not (D/'APPROVAL.json').exists();shutil.copy2(lp,D/'before_approval_ledger.json')
plan=R/'ChatGPT/world_model/evidence/rp14/prepare_r1/out/NEXT_ROUND_PLAN.json';proposal=read(plan)
assert proposal['new_terrain_attempts']==proposal['new_review_layouts']==1 and proposal['reserved_existing_seconds']==90
assert sha(R/proposal['profile']['path'])==proposal['profile']['sha256']
stamp=datetime.now(timezone.utc).isoformat()
approval=dict(author_verbatim='Proceed',context='Reply to the exact request for one terrain attempt and one review layout for the prepared v143 component comparison.',
    written_utc=stamp,plan_path=plan.relative_to(R).as_posix(),plan_sha256=sha(plan),added_owned_seconds=0,added_layouts=1,added_terrain_attempts=1,added_output_bytes=0,
    starting_owned_seconds=152.36,starting_output_bytes=3076127736,scientific_acceptance=False)
save(D/'APPROVAL.json',approval)
j['candidate_attempts_max']=17;al['terrain_attempts_cumulative_ceiling']=17;cl['terrain_attempts_remaining']=1
al['comparison_layouts_cumulative_ceiling']=155;cl['comparison_layouts_remaining']=1
cl['layout_note']+=' | 14 Nov author Proceed releases one v143 component attempt and one review; allowance155, historical40 overrun preserved. No added processing/storage.'
j['requested_path_review_approval_20261114']=approval;j['written_utc']=stamp;j['status']='REQUESTED_PATH_COMPONENT_REVIEW_AUTHORIZED'
assert sha(lp)==before;save(lp,j)
save(D/'CONTROL.json',dict(run_id='rr14',author='Proceed',written_utc=stamp,reservation_owned_seconds=90,reservation_output_bytes=100000000,
    network_bytes_cap=0,starting_owned_seconds=152.36,starting_output_bytes=3076127736,ledger_before_sha256=sha(lp),retention_before_sha256=sha(rp),
    aggregate_cpu_count=4,memory_bytes=4294967296,min_free_C_bytes=68719476736,layouts_authorized=1,terrain_attempts_authorized=1,
    attempts_started=0,render_jobs_started=0,jobs=[],unowned_failed_launch_seconds=0,
    production_manifest_sha256=sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')))
wrapper=(R/'ChatGPT/world_model/evidence/br14/run_job.ps1').read_text(encoding='utf-8-sig').replace('evidence/br14','evidence/rr14').replace('evidence/fi13/check_test_scope.py','evidence/rp14/check_test_scope.py')
(D/'run_job.ps1').write_text(wrapper,encoding='utf-8')
s=(R/'ChatGPT/world_model/evidence/br14/preflight.py').read_text(encoding='utf-8').replace('l3_plains_stage_v142','l3_plains_stage_v143')
s=s.replace("json.loads((a.root/'ChatGPT/world_model/evidence/fi13/prepare_r1/out/NEXT_ROUND_PLAN.json').read_text(encoding='cp1252'))","read(a.root/'ChatGPT/world_model/evidence/rp14/prepare_r1/out/NEXT_ROUND_PLAN.json')")
(D/'preflight.py').write_text(s,encoding='utf-8')
pointer=('**14 November author approval - requested-path component review released.** Author: "Proceed". Credits one terrain attempt and one R117 review layout for the exact rp14 proposal. '
    'Reserves 90 seconds and 100 MB from the existing 152.36 seconds and 3,076,127,736 output bytes, with no additional time/storage. '
    'Attempts16/17; layouts194/allowance155 preserve historical40 overrun and one newly available layout. One seed, no automatic retry or replacement. '
    'No full-size release, production-code change, source admission or scientific acceptance. Approval: ChatGPT/world_model/evidence/rr14/APPROVAL.json.')
for rel in ('AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md'):
    p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    p.write_bytes(bom+pointer.encode()+nl*2+raw[len(bom):])
print(json.dumps(approval,indent=2))
