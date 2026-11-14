"""Credit the approved bounded repair pass once, without terrain/layout authority."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil
D=Path(__file__).resolve().parent;R=D.parents[3]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
 old=p.read_bytes() if p.exists() else b'';raw=(json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode()
 if b'\r\n' in old:raw=raw.replace(b'\n',b'\r\n')
 if old.startswith(b'\xef\xbb\xbf'):raw=b'\xef\xbb\xbf'+raw
 tmp=p.with_name(p.name+'.fr13.tmp')
 with tmp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
 os.replace(tmp,p)
lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json';rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp);before=sha(lp);al=j['production_focused_plan_20261106']['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==1048 and cl['owned_seconds_remaining']==132.97 and cl['new_output_bytes_remaining']==3126137743
assert cl['comparison_layouts_used_cumulative']==193 and cl['comparison_layouts_remaining']==0 and j['candidate_attempts_used']==15
assert not (D/'APPROVAL.json').exists();shutil.copy2(lp,D/'before_approval_ledger.json')
plan=R/'ChatGPT/world_model/evidence/fd13/NEXT_ROUND_PLAN.json';stamp=datetime.now(timezone.utc).isoformat()
approval=dict(author_verbatim='Approve 400 seconds',written_utc=stamp,plan_path=plan.relative_to(R).as_posix(),plan_sha256=sha(plan),
 added_owned_seconds=400,added_layouts=0,added_terrain_attempts=0,added_output_bytes=0,starting_owned_seconds=532.97,starting_output_bytes=3126137743,scientific_acceptance=False)
save(D/'APPROVAL.json',approval);cl['owned_seconds_remaining']=532.97;al['owned_seconds_total']+=400;al['owned_seconds_remaining_at_record']+=400
j['bounded_drainage_repair_approval_20261113']=approval;j['written_utc']=stamp;j['status']='BOUNDED_DRAINAGE_CONTRACT_REPAIR_AUTHORIZED'
assert sha(lp)==before;save(lp,j)
save(D/'CONTROL.json',dict(run_id='fr13',author=approval['author_verbatim'],written_utc=stamp,reservation_owned_seconds=500,reservation_output_bytes=100000000,
 network_bytes_cap=20000000,mandatory_test_reserve_seconds=300,starting_owned_seconds=532.97,starting_output_bytes=3126137743,
 ledger_before_sha256=sha(lp),retention_before_sha256=sha(rp),aggregate_cpu_count=4,memory_bytes=4294967296,min_free_C_bytes=68719476736,
 layouts_authorized=0,terrain_attempts_authorized=0,jobs=[],unowned_failed_launch_seconds=0,production_manifest_sha256=sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')))
wrapper=(R/'ChatGPT/world_model/evidence/di13/run_job.ps1').read_text(encoding='utf-8-sig').replace('evidence/di13','evidence/fr13')
wrapper=wrapper.replace('$taskExtra=@()',"$env:NUMBA_CACHE_DIR=(Join-Path $taskJob 'w/n')\n$taskExtra=@()")
(D/'run_job.ps1').write_text(wrapper,encoding='utf-8')
for name in ('check_test_scope.py','capture_test_inputs.py'):
 shutil.copy2(R/'ChatGPT/world_model/evidence/di13'/name,D/name)
pointer=('**13 November author approval - bounded drainage repair and retained qualification released.** Author: "Approve 400 seconds". '
 'Credits 400 seconds once; starting balance 532.97 seconds and 3,126,137,743 bytes. The frozen fd13 plan reserves 500 seconds, including 300 for the fresh local suite, and 100 MB from existing storage. '
 'Scope: finite-cut feasibility and witnessed fixed-control outflow contracts, analytical regressions, retained source checks and independent real-control validation. '
 'No real terrain attempt, styled layout, elevation acquisition, source admission or cut-limit increase. Layouts193/allowance153 retain historical40 overrun; attempts15/15. '
 'Approval: ChatGPT/world_model/evidence/fr13/APPROVAL.json.')
for rel in ('AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md'):
 p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n';p.write_bytes(bom+pointer.encode()+nl*2+raw[len(bom):])
print(json.dumps(approval,indent=2))
