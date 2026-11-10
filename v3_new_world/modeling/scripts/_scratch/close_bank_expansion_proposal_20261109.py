"""Register the bank-expansion proposal in the ledger and records.
REUSE CHECK: close conventions of close_first_build_target_20261109 plus two
owner receipts (the clipped r1 render, never presented, and the corrected
r2). Both renders are counted as comparison layouts conservatively, the 8-9
Nov convention. Preserve all owners, counters and prior fields; no cap or
attempt amendment. Work-record append is binary with LF; CRLF 498.
"""
from pathlib import Path
import json,hashlib,datetime,shutil
root=Path(__file__).resolve().parents[4];s=root/'v3_new_world/modeling/scripts';ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';evd=root/'ChatGPT/world_model/evidence'
out=ev/'bank_expansion_close_20261109';out.mkdir();ip=out/'RETENTION.json'
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,j):Path(p).write_text(json.dumps(j,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
lp=ev/'repair25_approved_cycle_20261101.json';rp=root/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp);ret=read(rp)
assert j['candidate_attempts_used']==7 and len(j['owners'])==342 and j['status']=='FIRST_BUILD_TARGET_REGISTERED_BANK_EXPANSION_DECISION_OPEN'
docs=['CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md']
files=set()
for i,path in enumerate([lp,rp]+[root/p for p in docs]):
 q=out/('before_close_%d_'%i+Path(path).name);shutil.copy2(path,q);files.add(q)
stems=['bank_expansion_proposal_20261109_owner','bank_expansion_proposal_20261109_owner_r2']
owners=[];used=0.
for stem in stems:
 p=evd/(stem+'.result.json');r=read(p);start=read(p.with_name(stem+'.start.json'))
 assert r['accounting']['active_processes']==0 and r['state']=='WORKER_EXITED' and r['exit_code']==0 and all(Path(x['result'])!=p for x in j['owners'])
 row=dict(result=str(p),seconds=r['elapsed_seconds'],state=r['state'],active_processes=0,peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes'])
 owners.append(row);j['owners'].append(row);j['new_owned_seconds']+=r['elapsed_seconds'];used+=r['elapsed_seconds']
 for suffix in ('.start.json','.result.json','.lock'):
  q=p.with_name(stem+suffix)
  if q.exists():files.add(q)
 for key in ('work','out'):
  if Path(start[key]).is_dir():files.update(q for q in Path(start[key]).rglob('*') if q.is_file())
for rrow in j['owners']:assert read(rrow['result'])['accounting']['active_processes']==0
for d in (ev/'bank_expansion_proposal_20261109',ev/'bank_expansion_proposal_20261109_r2',ev/'_w_bep_20261109',ev/'_w_bep2_20261109'):
 files.update(q for q in d.rglob('*') if q.is_file())
files.update([s/'_scratch/bank_expansion_proposal_20261109.py',s/'_scratch/bank_expansion_proposal_20261109_r2.py',s/'_scratch/close_bank_expansion_proposal_20261109.py'])
prior=set()
for path in j['new_payload_inventories']:
 if Path(path).is_file():prior.update(str(Path(x['path']).resolve()) for x in read(path).get('files',[]))
files={p2 for p2 in files if str(p2.resolve()) not in prior}
rb=read(ev/'bank_expansion_proposal_20261109_r2/READBACK.json')
assert rb['status']=='BANK_EXPANSION_FOOTPRINT_PROPOSAL_NOT_ADOPTED'
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
status='BANK_EXPANSION_PROPOSAL_PRESENTED_AWAITING_AUTHOR'
j['status']=status;j['active_owner_report']=None;j['field_review_pending']=True
j['pending_decision']='Approve the LP-E024 bank-expansion footprints: option A (yellow, trio to +-28 km, gross bank 9,733 km2) or option C (orange, trio to +-25 km plus iowa_till and missouri_till candidates with fallback to A, gross 9,148 km2). Plate: bank_expansion_proposal_20261109_r2/proposal.png'
fp=j['production_focused_plan_20261106'];fp['status']=status;fp['charged_seconds_this_cycle']+=used;fp['execution_remaining_seconds']=j['new_owned_seconds_cap']-(j['new_owned_seconds']+j['unowned_failed_launch_seconds'])
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds']
j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+used,2)
cl['owned_seconds_remaining']=round(cl['owned_seconds_remaining']-used,2)
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+used,2)
al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-used,2)
cl['comparison_layouts_used_cumulative']=cl['comparison_layouts_used_cumulative']+2
cl['comparison_layouts_remaining']=cl['comparison_layouts_remaining']-2
cl['layout_note']=cl.get('layout_note','')+' | 9 Nov bank-expansion proposal: r1 clipped candidate text, never presented, retained; r2 presented; both counted conservatively.'
ca=fp['connected_adaptation'];rc=ca['receiving_correction'];ca['status']=status;rc['status']=status
rj=rc['receiving_join_20261108'];rj['status']='BANK_EXPANSION_PROPOSAL_PRESENTED'
rj['bank_expansion_proposal_20261109']=dict(
 readback=str(ev/'bank_expansion_proposal_20261109_r2/READBACK.json'),
 plate=rb['plate'],plate_sha256=rb['plate_sha256'],
 r1_note='bank_expansion_proposal_20261109 r1 retained: candidate text clipped at the right edge, never presented',
 options=rb['options'],candidates=rb['candidates'],unchanged=rb['unchanged'],
 consumer=rb['consumer'],
 awaiting='author approval of option A or C; acquisition, qualification, arrangement, sampling, constraints and the gated candidate follow in the recorded order')
j['written_utc']=now
q=out/'QUALIFICATION.json';save(q,dict(status=status,owner_rows=owners,all_owners=len(j['owners']),seconds_this_close=used,remaining_seconds=j['new_execution_seconds_remaining'],replacement_remaining_seconds=cl['owned_seconds_remaining'],layouts_used=cl['comparison_layouts_used_cumulative'],layouts_remaining=cl['comparison_layouts_remaining'],terrain_attempts_used=7,new_author_decision='bank-expansion option A or C'));files.add(q)
rows=[dict(path=str(p2),bytes=p2.stat().st_size,sha256=sha(p2)) for p2 in sorted(files)];payload=sum(x['bytes'] for x in rows)
inv=dict(schema='scoped-new-payload-inventory-v1',written_utc=now,files=rows,payload_bytes_excluding_inventory=payload,inventory_bytes=0,new_payload_bytes=payload,new_file_count=len(rows)+1,excluded='Existing accepted data and ledger/document rewrites; both proposal renders, scripts, receipts and snapshots counted.')
for _ in range(8):
 save(ip,inv);size=ip.stat().st_size
 if size==inv['inventory_bytes']:break
 inv['inventory_bytes']=size;inv['new_payload_bytes']=payload+size
assert ip.stat().st_size==inv['inventory_bytes']
j['new_cycle_payload_bytes']+=inv['new_payload_bytes'];j['new_payload_inventories'].append(str(ip))
cl['new_output_bytes_this_cycle']=cl['new_output_bytes_this_cycle']+inv['new_payload_bytes']
cl['new_output_bytes_remaining']=cl['new_output_bytes_remaining']-inv['new_payload_bytes']
al['new_output_bytes_remaining_at_record']=al['new_output_bytes_remaining_at_record']-inv['new_payload_bytes']
save(lp,j)
free=shutil.disk_usage(root).free;assert free>=j['min_free_bytes']
ret['new_payload_bytes_since_audit']+=inv['new_payload_bytes'];ret['current_free_disk_bytes']=free;ret['written_utc']=now
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=inv['new_payload_bytes'],new_file_count=inv['new_file_count'],written_utc=now))
save(rp,ret)
pointer=f'**9 November (bank proposal) – THE LP-E024 EXPANSION FOOTPRINTS AWAIT THE AUTHOR (A or C).** The acquisition-footprint proposal is presented (bank_expansion_proposal_20261109_r2/proposal.png, sha {rb["plate_sha256"][:16]}...): option A widens the qualified trio to +-28 km (gross bank 9,733 km2 against the 7,774 km2 editable basin); option C widens to +-25 km and adds two new till-plain candidates, iowa_till (41.00 N 94.20 W) and missouri_till (39.90 N 92.90 W), each +-17 km, subject to the full discovery/qualification gates with fallback to A (gross 9,148 km2). The three non-US anchors and every existing approval are preserved; exclusion cuts and all per-source gates run after acquisition. Charges {used:.2f} s owned; layouts now {cl["comparison_layouts_used_cumulative"]}/101 ({cl["comparison_layouts_remaining"]} remain; the clipped r1 was never presented and is counted conservatively); attempts 7/14; replacement clock {cl["owned_seconds_remaining"]:.2f} s. On approval: acquisition, qualification, basin arrangement, sampling, course constraints, then the gated candidate.'
for rel in docs:
 path=root/rel;b=path.open('rb').read();term=b'\r\n' if b.split(b'\n',1)[0].endswith(b'\r') else b'\n'
 with path.open('wb') as f:f.write(pointer.encode('utf-8')+term+b);f.flush()
summary=dict(owners=len(j['owners']),seconds_this_close=used,replacement_remaining=cl['owned_seconds_remaining'],layouts=cl['comparison_layouts_used_cumulative'],new_bytes=inv['new_payload_bytes'],new_files=inv['new_file_count'],free_disk_bytes=free)
plan=root/'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md';before=plan.open('rb').read().count(b'\r\n');assert before==498
entry='''
### 9 November (bank proposal) – the LP-E024 expansion footprints presented for mask approval
On the author’s "Yes, proposal", the acquisition-footprint proposal for unit-1 seed preparation was built on the 5 November pattern and presented. The plate (bank_expansion_proposal_20261109_r2/proposal.png) shows, for each of the three qualified US neighborhoods, the acquired 38 km hillshade centered in the proposed acquisition box with the approved 5 November mask in cyan, the option-C +-25 km box in orange and the option-A +-28 km box in yellow, the unacquired ring explicit and gray, nothing fabricated for unacquired ground. Option A: the trio alone reaches a gross bank of 9,733 km2 against the 7,774 km2 editable basin, with no new sources or qualification lineages. Option C: the trio at +-25 km plus two new dissected-till-plain candidates in the same subclass family, iowa_till (41.00 N, 94.20 W) and missouri_till (39.90 N, 92.90 W), each +-17 km and subject to the full discovery, acquisition and qualification gates with recorded fallback to option A, for a gross 9,148 km2 and stronger cross-region variety against the open sheet-scale repetition concern (TA-011). The three non-US anchors stay unchanged; every existing reference and approval is preserved; per-source exclusion cuts, imagery, datum, variety and no-copy gates run after acquisition; the plate approves footprints only. The first render clipped the candidate description text at the page edge, was never presented, and is retained; both renders are counted as comparison layouts conservatively (now 93 of 101, 8 remaining). Two owner receipts; no acquisition, terrain attempt or admission. The decision (A or C) is the author’s; on approval the recorded order follows: acquisition, qualification, basin arrangement, receiving-aware sampling, course constraints, then the gated candidate fit.
'''
with plan.open('ab') as f:f.write(entry.encode('utf-8')+b'Close checkpoint: '+json.dumps(summary).encode()+b'\n')
after=plan.open('rb').read().count(b'\r\n');assert after==498,(before,after)
print(json.dumps(summary,indent=2))
