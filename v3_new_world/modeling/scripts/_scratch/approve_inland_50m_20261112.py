"""Record the explicit full-size test allowance using the existing ledger."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,d):
    old=p.read_bytes() if p.exists() else b'';raw=(json.dumps(d,indent=2,ensure_ascii=False)+'\n').encode()
    if b'\r\n' in old:raw=raw.replace(b'\n',b'\r\n')
    t=p.with_name(p.name+'.approval.tmp')
    with t.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(t,p)
lp=B/'repair25_approved_cycle_20261101.json';before=sha(lp);j=read(lp)
al=j['production_focused_plan_20261106']['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==883 and cl['owned_seconds_remaining']==220.81 and cl['new_output_bytes_remaining']==4999107360
assert j['candidate_attempts_used']==14 and cl['terrain_attempts_remaining']==cl['comparison_layouts_remaining']==0
O=B/'inland_50m_approval_20261112';O.mkdir();shutil.copy2(lp,O/'before_ledger.json')
request=B/'full_run_plan_checkpoint_20261112/REQUEST.json';plan=R/'ChatGPT/world_model/FULL_RUN_EXECUTION_PLAN_2026-11-12.md'
approval=dict(schema='inland-50m-author-approval-v1',written_utc=datetime.now(timezone.utc).isoformat(),
    author_verbatim='Approved: add 1,600 processing seconds, one terrain attempt and one review layout. Proceed with the 50m inland Lishan and Palantine test plate.',
    request=dict(path=request.relative_to(R).as_posix(),sha256=sha(request)),plan_sha256=sha(plan),
    execution_authorized=True,added_owned_seconds=1600,added_terrain_attempts=1,added_layouts=1,added_output_bytes=0,
    starting_owned_seconds=1820.81,starting_output_bytes=4999107360,terrain_attempt_ceiling=15,layout_ceiling=127,
    round_seconds_cap=1800,round_output_bytes_cap=3000000000,scientific_acceptance=False)
save(O/'APPROVAL.json',approval)
cl['owned_seconds_remaining']=1820.81;cl['terrain_attempts_remaining']=1;cl['comparison_layouts_remaining']=1
al['owned_seconds_total']+=1600;al['owned_seconds_remaining_at_record']+=1600
al['terrain_attempts_cumulative_ceiling']=15;al['comparison_layouts_cumulative_ceiling']=127;j['candidate_attempts_max']=15
j['inland_50m_approval_20261112']=approval;j['status']='INLAND_50M_SINGLE_ATTEMPT_AND_LAYOUT_AUTHORIZED';j['written_utc']=approval['written_utc']
assert sha(lp)==before;save(lp,j)
pointer='**12 November author approval - first full-size inland 50 m test released.** Author approves +1,600 owned seconds, one terrain attempt and one review layout for the exact full-run plan. Balance 1,820.81 seconds and 4,999,107,360 output bytes; attempts 14/15 and layouts 126/127. Use the 1,800-second round, 900-second candidate, 16 GiB generation job, four CPUs and 3 GB existing output reservation. Preserve all registered controls and local interfaces; one seed, no automatic terrain retry. Approval: ChatGPT/world_model/evidence/LP_R04_20261025/inland_50m_approval_20261112/APPROVAL.json. Live record: ChatGPT/world_model/INLAND_50M_TEST_2026-11-12.md. Whole-sheet/sea continuation and scientific acceptance are not implied.'
for rel in ('AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md'):
    p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    p.write_bytes(bom+pointer.encode()+nl*2+raw[len(bom):])
print(json.dumps(approval,indent=2))
