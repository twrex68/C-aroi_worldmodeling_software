"""Release the exact pending single-attempt/layout plan after author Continue."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil
D=Path(__file__).resolve().parent;R=D.parents[3]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
    old=p.read_bytes() if p.exists() else b'';raw=(json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode()
    if b'\r\n' in old:raw=raw.replace(b'\n',b'\r\n')
    if old.startswith(b'\xef\xbb\xbf'):raw=b'\xef\xbb\xbf'+raw
    tmp=p.with_name(p.name+'.br14.tmp')
    with tmp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(tmp,p)
lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json'
rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp);before=sha(lp);al=j['production_focused_plan_20261106']['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==1072 and cl['owned_seconds_remaining']==315.66 and cl['new_output_bytes_remaining']==3095511514
assert j['candidate_attempts_used']==j['candidate_attempts_max']==15
assert cl['comparison_layouts_used_cumulative']==193 and cl['comparison_layouts_remaining']==0 and al['comparison_layouts_cumulative_ceiling']==153
assert not (D/'APPROVAL.json').exists();assert sha(D/'before_approval_ledger.json')==before
plan=R/'ChatGPT/world_model/evidence/fi13/prepare_r1/out/NEXT_ROUND_PLAN.json';proposal=json.loads(plan.read_text(encoding='cp1252'))
assert proposal['new_terrain_attempts']==proposal['new_review_layouts']==1 and proposal['reserved_existing_seconds']==180
assert sha(R/proposal['profile']['path'])==proposal['profile']['sha256']
stamp=datetime.now(timezone.utc).isoformat()
approval=dict(author_verbatim='Continue',context='Proceeding with the exact pending one-attempt/one-layout component comparison stated in the preceding request and final response.',
    written_utc=stamp,plan_path=plan.relative_to(R).as_posix(),plan_sha256=sha(plan),
    added_owned_seconds=0,added_layouts=1,added_terrain_attempts=1,added_output_bytes=0,
    starting_owned_seconds=315.66,starting_output_bytes=3095511514,scientific_acceptance=False)
save(D/'APPROVAL.json',approval)
j['candidate_attempts_max']=16;al['terrain_attempts_cumulative_ceiling']=16;cl['terrain_attempts_remaining']=1
al['comparison_layouts_cumulative_ceiling']=154;cl['comparison_layouts_remaining']=1
cl['layout_note']+=' | 14 Nov author Continue releases the exact one-component-attempt and one-layout plan; allowance154, historical40 overrun preserved. No added processing/storage.'
j['bounded_component_review_approval_20261114']=approval;j['written_utc']=stamp;j['status']='BOUNDED_COMPONENT_REVIEW_AUTHORIZED'
assert sha(lp)==before;save(lp,j)
save(D/'CONTROL.json',dict(run_id='br14',author=approval['author_verbatim'],written_utc=stamp,reservation_owned_seconds=180,
    reservation_output_bytes=100000000,network_bytes_cap=0,starting_owned_seconds=315.66,starting_output_bytes=3095511514,
    ledger_before_sha256=sha(lp),retention_before_sha256=sha(rp),aggregate_cpu_count=4,memory_bytes=4294967296,min_free_C_bytes=68719476736,
    layouts_authorized=1,terrain_attempts_authorized=1,attempts_started=0,render_jobs_started=0,jobs=[],unowned_failed_launch_seconds=1,
    production_manifest_sha256=sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')))
wrapper=(R/'ChatGPT/world_model/evidence/fp13/run_job.ps1').read_text(encoding='utf-8-sig').replace('evidence/fp13','evidence/br14')
wrapper=wrapper.replace('evidence/fr13/check_test_scope_v2.py','evidence/fi13/check_test_scope.py').replace('$taskSpent=0.0','$taskSpent=[double]$taskCtl.unowned_failed_launch_seconds')
wrapper=wrapper.replace('$taskCtl.jobs+=', '''if($Job -like 'candidate*'){
 if($taskCtl.attempts_started -ge 1){throw 'One attempt only; no automatic retry'}
 $preflight=Get-Content -Raw -LiteralPath (Join-Path $taskRound 'preflight_r1/out/PREFLIGHT.json')|ConvertFrom-Json
 if($preflight.passed -ne $true){throw 'Preflight required'}
 $taskCtl.attempts_started=1
}
if($Job -like 'render*'){
 if($taskCtl.render_jobs_started -ge 1){throw 'One review only; no replacement layout'}
 $taskCtl.render_jobs_started=1
}
$taskCtl.jobs+=''')
(D/'run_job.ps1').write_text(wrapper,encoding='utf-8')
pointer=('**14 November author continuation - bounded component attempt and review released.** Author: "Continue", following the exact pending one-attempt/one-layout proposal. '
    'Credits one attempt and one R117 layout only; 180 seconds and 100 MB reserved from the existing 315.66 seconds and 3,095,511,514 bytes. '
    'Attempts15/16; layouts193/allowance154 retain the historical40 overrun and one newly available layout. One fixed seed, no automatic terrain retry or replacement layout. '
    'No full-size generation, source acquisition/admission, numerical-code edit or scientific acceptance. The 405-test local pass is applicable only while all inputs remain unchanged. '
    'Approval: ChatGPT/world_model/evidence/br14/APPROVAL.json.')
for rel in ('AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md'):
    p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    p.write_bytes(bom+pointer.encode()+nl*2+raw[len(bom):])
print(json.dumps(approval,indent=2))
