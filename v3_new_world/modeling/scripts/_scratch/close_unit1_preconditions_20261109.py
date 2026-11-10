"""Record the unit-1 plan approval and the P2-P5 precondition results.
REUSE CHECK: close_unit1_plan_20261109 conventions plus one owner receipt
(the preconditions evidence run). Preserve all owners, counters and prior
fields; no cap or attempt amendment. Work-record append is binary with LF;
the plan file's CRLF count stays 498.
"""
from pathlib import Path
import json,hashlib,datetime,shutil
root=Path(__file__).resolve().parents[4];s=root/'v3_new_world/modeling/scripts';ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';evd=root/'ChatGPT/world_model/evidence'
out=ev/'unit1_preconditions_close_20261109';out.mkdir();ip=out/'RETENTION.json'
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,j):Path(p).write_text(json.dumps(j,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
lp=ev/'repair25_approved_cycle_20261101.json';rp=root/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp);ret=read(rp)
assert j['candidate_attempts_used']==7 and len(j['owners'])==340 and j['status']=='UNIT1_COMPLETE_SUPPORT_PLAN_AWAITING_AUTHOR'
docs=['CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md']
files=set()
for i,path in enumerate([lp,rp]+[root/p for p in docs]):
 q=out/('before_close_%d_'%i+Path(path).name);shutil.copy2(path,q);files.add(q)
stem='unit1_preconditions_20261109_owner'
p=evd/(stem+'.result.json');r=read(p);start=read(p.with_name(stem+'.start.json'))
assert r['accounting']['active_processes']==0 and r['state']=='WORKER_EXITED' and r['exit_code']==0 and all(Path(x['result'])!=p for x in j['owners'])
row=dict(result=str(p),seconds=r['elapsed_seconds'],state=r['state'],active_processes=0,peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes'])
j['owners'].append(row);j['new_owned_seconds']+=r['elapsed_seconds'];used=float(r['elapsed_seconds'])
for suffix in ('.start.json','.result.json','.lock'):
 q=p.with_name(stem+suffix)
 if q.exists():files.add(q)
for key in ('work','out'):
 if Path(start[key]).is_dir():files.update(q for q in Path(start[key]).rglob('*') if q.is_file())
for rrow in j['owners']:assert read(rrow['result'])['accounting']['active_processes']==0
for d in (ev/'unit1_preconditions_20261109',ev/'_w_u1pc_20261109'):
 files.update(q for q in d.rglob('*') if q.is_file())
files.update([s/'_scratch/unit1_preconditions_20261109.py',s/'_scratch/close_unit1_preconditions_20261109.py'])
prior=set()
for path in j['new_payload_inventories']:
 if Path(path).is_file():prior.update(str(Path(x['path']).resolve()) for x in read(path).get('files',[]))
files={p2 for p2 in files if str(p2.resolve()) not in prior}
pc=read(ev/'unit1_preconditions_20261109/READBACK.json')
assert pc['p3']['overlap'] is False and pc['p4']['disjoint'] is True
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
status='UNIT1_PLAN_APPROVED_PRECONDITIONS_P2_P5_GREEN_P1_NEXT'
j['status']=status;j['active_owner_report']=None;j['field_review_pending']=False
j['pending_decision']='Confirm the named receiving water at the outlet: the saved course reaches sea level at 34.265 N 85.082 E on the LP east coast, read as the KUNIS SEA (unit1_preconditions_20261109 P2); the footprint is an accepted interpretation, not yet a snapped polygon'
fp=j['production_focused_plan_20261106'];fp['status']=status;fp['charged_seconds_this_cycle']+=used;fp['execution_remaining_seconds']=j['new_owned_seconds_cap']-(j['new_owned_seconds']+j['unowned_failed_launch_seconds'])
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds']
j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+used,2)
cl['owned_seconds_remaining']=round(cl['owned_seconds_remaining']-used,2)
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+used,2)
al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-used,2)
ca=fp['connected_adaptation'];rc=ca['receiving_correction'];ca['status']=status;rc['status']=status
rj=rc['receiving_join_20261108'];rj['status']='UNIT1_PLAN_APPROVED_P1_CONSTRAINTS_NEXT'
rj['unit1_plan_approval_20261109']=dict(author_reply='Yes, approved',reply_date='2026-11-09',recorded_utc=now,
 plan='ChatGPT/world_model/LP_UNIT1_COMPLETE_SUPPORT_PLAN_2026-11-09.md',plan_sha256='dfa77a0532b5f2cc0d1688d968c0add9b286fd542b913c0ec2ee26b8112942e5',
 scope='Releases preconditions P1-P5 and then the candidate fit (attempt 1 of the 7 remaining) under the recorded gates; it is not terrain, drainage or morphology acceptance.')
rj['unit1_preconditions_20261109']=dict(readback=str(ev/'unit1_preconditions_20261109/READBACK.json'),
 p2=dict(terminal_lat_lon=pc['p2']['terminal_lat_lon'],named_water_reading=pc['p2']['named_water_reading'],monotone_descent=True,author_confirmation_requested=True),
 p3=dict(overlap=False,separation_km=pc['p3']['nearest_separation_km'],note='TA-019 does not gate this unit; the raise-mask frame question stays open for Carrand-area work'),
 p4=dict(disjoint=True,rim_cells=1168),p5=pc['p5']['clarabel'],
 p1_next='unit-scale course constraints from the prescribed basin drainage, then seed preparation, then the gated candidate fit')
j['written_utc']=now
q=out/'QUALIFICATION.json';save(q,dict(status=status,owner_row=row,all_owners=len(j['owners']),seconds_this_close=used,remaining_seconds=j['new_execution_seconds_remaining'],replacement_remaining_seconds=cl['owned_seconds_remaining'],layouts_used=91,terrain_attempts_used=7,new_author_decision='Kunis Sea naming confirmation'));files.add(q)
rows=[dict(path=str(p2),bytes=p2.stat().st_size,sha256=sha(p2)) for p2 in sorted(files)];payload=sum(x['bytes'] for x in rows)
inv=dict(schema='scoped-new-payload-inventory-v1',written_utc=now,files=rows,payload_bytes_excluding_inventory=payload,inventory_bytes=0,new_payload_bytes=payload,new_file_count=len(rows)+1,excluded='Existing accepted data and ledger/document rewrites; the preconditions evidence, scripts and snapshots counted.')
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
pointer=f'**9 November (late) – UNIT-1 PLAN APPROVED; PRECONDITIONS P2-P5 GREEN; P1 NEXT.** The author approved the complete-support plan ("Yes, approved"). Saved evidence (unit1_preconditions_20261109, one owner receipt {used:.2f} s): P2, the prescribed receiving course descends monotonically from the outlet to SEA LEVEL at 34.265 N 85.082 E on the LP east coast, read as the KUNIS SEA (the P1d/P1e closures bound that water; CONFIRMATION REQUESTED, the footprint is not yet a snapped polygon); P3, the R138 falls / Carrand raise site is 4,179.6 km from the unit frame, no overlap, so TA-019 does not gate this unit; P4, the 1,168-cell protected Riftlands rim lies wholly north of the frame native rows, untouched; P5, clarabel 0.11.1 re-verified, free disk green. Next: P1 unit-scale course constraints, then seed preparation, then the gated candidate fit (attempt 1 of 7 remaining). Replacement clock {cl["owned_seconds_remaining"]:.2f} s; attempts 7/14, layouts 91/101.'
for rel in docs:
 path=root/rel;b=path.open('rb').read();term=b'\r\n' if b.split(b'\n',1)[0].endswith(b'\r') else b'\n'
 with path.open('wb') as f:f.write(pointer.encode('utf-8')+term+b);f.flush()
summary=dict(owners=len(j['owners']),seconds_this_close=used,replacement_remaining=cl['owned_seconds_remaining'],new_bytes=inv['new_payload_bytes'],new_files=inv['new_file_count'],free_disk_bytes=free)
plan=root/'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md';before=plan.open('rb').read().count(b'\r\n');assert before==498
entry='''
### 9 November (late) – the unit-1 plan approved; preconditions P2-P5 green
The author approved the complete-support plan ("Yes, approved", 2026-11-09), releasing preconditions P1-P5 and then the gated candidate fit. The P2-P5 evidence ran as one owned, read-only pass (unit1_preconditions_20261109). P2: the saved prescribed receiving path (holistic_receiving_qualification_20261102, 457 samples) descends monotonically (maximum sample-to-sample rise -0.146 m, i.e. every step falls) from the outlet to sea level at native (3870, 5508) = 34.265 N, 85.082 E on the LP east coast; by the P1c/P1d/P1e boundary registrations (Libera marks at longitudes 8-32 E on the far side of the continent; the three authored Kunis closures at 75-100 E bounding the eastern water), that shore is read as the KUNIS SEA, W-SEA-KUNIS, and the author’s confirmation is requested because both footprints remain accepted source-image interpretations, not snapped polygons. P3: the registered R138 falls site (control_LPF-b1_full.json, native bbox on the S12 grid) converts to 62.1-62.7 N, 73.97 E, which is 4,179.6 km from the unit frame with no bbox overlap, so the unresolved raise-mask frame (TA-019) does not gate this unit and stays open for any future Carrand-area work. P4: the 1,168-cell protected Riftlands rim component (native rows 3318-3364) lies wholly north of the unit frame’s native extent (rows 3380-3473) and every cell carries protect=true; the unit writes nothing there. P5: clarabel 0.11.1 re-verified after the host restoration; free disk well above the floor; the repository head recorded. Next, in order: P1, the unit-scale course constraints from the prescribed basin drainage by the window method; unit seed preparation; then the candidate fit as attempt 1 of the 7 remaining under the plan’s 3,600 s / 32 GiB gates. Nothing here is terrain, pond, drainage or morphology acceptance.
'''
with plan.open('ab') as f:f.write(entry.encode('utf-8')+b'Close checkpoint: '+json.dumps(summary).encode()+b'\n')
after=plan.open('rb').read().count(b'\r\n');assert after==498,(before,after)
print(json.dumps(summary,indent=2))
