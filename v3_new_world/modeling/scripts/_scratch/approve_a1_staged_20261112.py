"""Record the explicit staged allowance once, using the existing ledger recipe."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def publish(p,raw):
    t=p.with_name(p.name+'.staged-approval.tmp')
    with t.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(t,p)
def save(p,v):
    old=p.read_bytes() if p.exists() else b'';s=json.dumps(v,indent=2,ensure_ascii=False)+'\n'
    if b'\r\n' in old:s=s.replace('\n','\r\n')
    publish(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+s.encode())
p=B/'repair25_approved_cycle_20261101.json';j=read(p);al=j['production_focused_plan_20261106']['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==695 and cl['owned_seconds_remaining']==102.98 and cl['new_output_bytes_remaining']==158232080
assert cl['comparison_layouts_remaining']==0 and cl['terrain_attempts_used_cumulative']==7
O=B/'a1_staged_approval_20261112';O.mkdir();docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for i,f in enumerate([p]+[R/d for d in docs]):shutil.copy2(f,O/f'before_{i}_{f.name}')
plan=R/'ChatGPT/world_model/A1_GAP_AND_50M_PREFLIGHT_2026-11-11.md';stamp=datetime.now(timezone.utc).isoformat()
approval=dict(written_utc=stamp,author_local_date='2026-11-12',author_reply_verbatim='Confirmed, continue',plan=str(plan.relative_to(R)),plan_sha256=sha(plan),
    added_owned_seconds=5400,added_output_bytes=6000000000,added_layouts=8,starting_owned_seconds=5502.98,starting_output_bytes=6158232080,
    stage_seconds=dict(source_qualification=1200,integration=900,conditional_first_unit=2400,independent_checks_review=900),
    stage_output_bytes=dict(source_qualification=750000000,integration=1250000000,conditional_first_unit=3000000000,independent_checks_review=1000000000),
    source_confirmation_required=True,arrangement_confirmation_required=True,conditional_fit_authority='Only after exact source-mask and arrangement confirmation and all measured launch gates. One initial unit and at most one diagnosed correction within remaining allowance.',
    newly_admitted_km2=0,immediate_composition_or_fitting=False,new_centres=False,attempt_ceiling=14,layout_ceiling=120)
save(O/'APPROVAL.json',approval)
cl['owned_seconds_remaining']+=5400;cl['new_output_bytes_remaining']+=6000000000;cl['comparison_layouts_remaining']+=8
al['owned_seconds_total']+=5400;al['owned_seconds_remaining_at_record']+=5400;al['new_output_bytes_total']+=6000000000;al['new_output_bytes_remaining_at_record']+=6000000000;al['comparison_layouts_cumulative_ceiling']+=8
j['a1_staged_approval_20261112']=dict(path=str(O/'APPROVAL.json'),sha256=sha(O/'APPROVAL.json'),**approval);j['status']='A1_STAGED_ALLOWANCE_APPROVED_SOURCE_REVIEW_FIRST';j['written_utc']=stamp
save(p,j)
pointer=('**12 November author approval - staged A1 qualification and 50 m test-unit allowance.** Author: "Confirmed, continue". Adds 5,400 owned seconds, 6 GB and eight layouts to the exact staged plan. Starting balance: 5,502.98 seconds, 6,158,232,080 output bytes, eight layouts (112/120), attempts 7/14. Qualify retained Spanish strips first; exact source masks and arrangement still need confirmation before a conditional first-unit fit. One initial attempt and at most one diagnosed correction within the allowance. A1 admission stays 7,559.235000 km2, deficit 214.765000 km2 before selection losses, USGS 84.878918 percent. Approval: evidence/LP_R04_20261025/a1_staged_approval_20261112/APPROVAL.json. Record: ChatGPT/world_model/A1_STRIP_QUALIFICATION_2026-11-12.md. No immediate source admission, composition or fitting.')
for rel in docs:
    f=R/rel;raw=f.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';publish(f,bom+pointer.encode()+b'\n\n'+raw[len(bom):])
print(json.dumps(dict(seconds=cl['owned_seconds_remaining'],bytes=cl['new_output_bytes_remaining'],layouts=cl['comparison_layouts_remaining'])))
