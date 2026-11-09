"""Close the attempt-7 acceptance and window checks in the ledger and records.
REUSE CHECK: close_receiving_continuation_20261107 accounting conventions;
the recorded acceptance, saved surface checks and water interpretation.
Preserve all owners, counters and prior fields; no cap or attempt amendment.
Work-record append is binary with LF; the plan file's CRLF count stays 498.
"""
from pathlib import Path
import json,hashlib,datetime,shutil
root=Path(__file__).resolve().parents[4];s=root/'v3_new_world/modeling/scripts';ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'attempt7_checks_close_20261109';out.mkdir();ip=out/'RETENTION.json'
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,j):Path(p).write_text(json.dumps(j,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
lp=ev/'repair25_approved_cycle_20261101.json';rp=root/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp);ret=read(rp)
assert j['candidate_attempts_used']==7 and len(j['owners'])==307 and j['status']=='ATTEMPT7_DETAIL_ACCEPTED_WATER_BANK_NOVELTY_CHECKS_OPEN'
docs=['CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md']
files=set()
for i,path in enumerate([lp,rp]+[root/p for p in docs]):
 q=out/('before_close_%d_'%i+Path(path).name);shutil.copy2(path,q);files.add(q)
names=['receiving_fit_surface_checks_20261109','receiving_fit_water_interpretation_20261109'];owners=[]
for name in names:
 p=root/'ChatGPT/world_model/evidence'/f'{name}_owner.result.json';r=read(p);start=read(p.with_name(name+'_owner.start.json'))
 assert r['accounting']['active_processes']==0 and r['state']=='WORKER_EXITED' and all(Path(x['result'])!=p for x in j['owners'])
 row=dict(result=str(p),seconds=r['elapsed_seconds'],state=r['state'],active_processes=0,peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes'])
 owners.append(row);j['owners'].append(row);j['new_owned_seconds']+=r['elapsed_seconds']
 for suffix in ('.start.json','.result.json','.lock'):
  q=p.with_name(name+'_owner'+suffix)
  if q.exists():files.add(q)
 for key in ('work','out'):files.update(q for q in Path(start[key]).rglob('*') if q.is_file())
 files.add(s/'_scratch'/(name+'.py'))
for row in j['owners']:assert read(row['result'])['accounting']['active_processes']==0
for d in (ev/'receiving_fit_acceptance_20261109',ev/'_w_rfsc_20261109',ev/'_w_rfwi_20261109',ev/'receiving_fit_surface_checks_20261109',ev/'receiving_fit_water_interpretation_20261109'):
 files.update(q for q in d.rglob('*') if q.is_file())
files.update([s/'_scratch/record_attempt7_field_review_20261109.py',s/'_scratch/close_attempt7_water_checks_20261109.py'])
prior=set()
for path in j['new_payload_inventories']:
 if Path(path).is_file():prior.update(str(Path(r['path']).resolve()) for r in read(path).get('files',[]))
assert not any(str(p.resolve()) in prior for p in files)
sc=read(ev/'receiving_fit_surface_checks_20261109/READBACK.json');wi=read(ev/'receiving_fit_water_interpretation_20261109/READBACK.json')
assert sc['status']=='R5_SURFACE_CHECKS_SAVED' and wi['status']=='WINDOW_WATER_INTERPRETATION_FORCING_BOUND_NOT_ACCEPTANCE'
used=sum(r['seconds'] for r in owners);now=datetime.datetime.now(datetime.timezone.utc).isoformat()
status='UNIT1_ATTEMPT7_ACCEPTED_WINDOW_CHECKS_COMPLETE_CONTINUATION_OPEN'
j['status']=status;j['active_owner_report']=None;j['field_review_pending']=False;j['pending_decision']=None
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds']
j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp=j['production_focused_plan_20261106'];fp['status']=status;fp['charged_seconds_this_cycle']+=used;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+used,2)
cl['owned_seconds_remaining']=round(cl['owned_seconds_remaining']-used,2)
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+used,2)
al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-used,2)
ca=fp['connected_adaptation'];rc=ca['receiving_correction'];ca['status']=status;rc['status']=status
rj=rc['receiving_join_20261108'];rj['status']='RECEIVING_JOIN_ATTEMPT7_ACCEPTED_CHECKS_COMPLETE'
rj['surface_checks']=str(ev/'receiving_fit_surface_checks_20261109/READBACK.json')
rj['water_interpretation']=str(ev/'receiving_fit_water_interpretation_20261109/READBACK.json')
rj['findings_20261109']=dict(
 depressions=dict(components=464,exact_level_pool=464,stage_connected=391,cells_below_spill=9725,total_capacity_m3=12027740.63,maximum_depth_m=10.5448),
 bank_containment=dict(nodes=394,observed_both_sides=394,nonpositive_margin_nodes=5,violating='nodes 389-393 at the open downstream footprint boundary',median_margins_m=[33.26,36.50]),
 flat_reaches=dict(mean_slope_m_per_m=0.001349,flat_runs_below_1mm_per_m=38,total_flat_m=1324.3,longest_flat_m=95.7,node_sampling_note='157 adverse bank-node steps reflect 29 m bilinear course sampling across fitted detail; the 38,075-edge constraint graph itself descends exactly'),
 repetition=dict(exact_copies=0,largest_1cm_patch_cells=118,single_use_per_source=True),
 water=dict(classes=wi['classes'],perennial_mean_wet_area_m2=round(wi['perennial_mean_wet_area_m2'],1),edge_routed_annual_m3=round(wi['edge_routed_annual_m3'],1),window_mean_runoff_mm_yr=45.85,course_pools=len(wi['course_pool_labels'])))
rj['drainage_disposition_20261109']='The 687 raw internal terminals resolve to 464 exact level-pool components. Under the approved frozen forcing bound to actual window catchments through the qualified transient kernel, every solved component either spills (112 perennial-spilling) or holds water seasonally (279); none is a closed perennial terminal lake and none dries to a defect-like empty pit. The near-flat course reads as seasonal wet reaches with a few perennial spilling ponds: transient storage on a low-gradient receiving plain, not fitting defects. 73 multi-part-stage components need a pool-merge hierarchy before their water can be solved. Recorded as disposition evidence; pond, lake and drainage ACCEPTANCE stay with the author and the scientific gates.'
fp['production_readiness_direction']=fp.get('production_readiness_direction')
j['written_utc']=now
q=out/'QUALIFICATION.json';save(q,dict(status=status,owners=owners,all_owners_stopped=len(j['owners']),seconds_this_close=used,remaining_seconds=j['new_execution_seconds_remaining'],layouts_used=91,terrain_attempts_used=7,field_review_accepted='Yes, retained (2026-11-09)',water_interpretation=wi['classes'],new_author_decision=None));files.add(q)
rows=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files)];payload=sum(r['bytes'] for r in rows)
inv=dict(schema='scoped-new-payload-inventory-v1',written_utc=now,files=rows,payload_bytes_excluding_inventory=payload,inventory_bytes=0,new_payload_bytes=payload,new_file_count=len(rows)+1,excluded='Existing accepted data and ledger/document rewrites; new snapshots, scripts, owner reports and check records counted.')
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
pointer=f'**9 November – ATTEMPT-7 DETAIL ACCEPTED; WINDOW WATER/BANK/NOVELTY CHECKS COMPLETE.** Author accepted the attempt-7 fitted detail ("Yes, retained", r2 plate). Saved-surface checks on receiving_join_fit_20261108_r5: 464 exact level-pool depressions (391 stage-connected, capacity 12.03 M m3, max depth 10.54 m); observed-bank containment holds on 389 of 394 course nodes (the 5 non-contained are the open downstream footprint-boundary end); no exact source copies (largest 1 cm datum-removed patch 118 cells of 84,114). Approved frozen forcing (air2d v4/precip v8, loader-verified) bound to actual window catchments through the qualified transient kernel: 279 seasonal, 112 perennial-spilling, 0 dry, 0 closed perennial; 73 multi-part components need a pool-merge hierarchy. Disposition recorded, NOT pond/drainage acceptance; onward receiving continuation, outlet calibration, sheet-scale novelty and production-field qualification remain open. {j["new_execution_seconds_remaining"]:.2f} s owned remain; attempts 7/14, layouts 91/101. Evidence: LP_R04_20261025/receiving_fit_surface_checks_20261109, .../receiving_fit_water_interpretation_20261109, .../receiving_fit_acceptance_20261109.'
for rel in docs:
 path=root/rel;b=path.open('rb').read();term=b'\r\n' if b.split(b'\n',1)[0].endswith(b'\r') else b'\n'
 with path.open('wb') as f:f.write(pointer.encode('utf-8')+term+b);f.flush()
summary=dict(owners=len(j['owners']),seconds_this_close=used,remaining_seconds=j['new_execution_seconds_remaining'],new_bytes=inv['new_payload_bytes'],new_files=inv['new_file_count'],since_audit_bytes=ret['new_payload_bytes_since_audit'],free_disk_bytes=free)
plan=root/'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md';before=plan.open('rb').read().count(b'\r\n');assert before==498
entry='''
### 9 November – attempt-7 detail accepted; window water, bank and repetition checks complete
The author accepted the attempt-7 fitted detail ("Yes, retained", 2026-11-09) against the corrected r2 candidate plate; acceptance covers retained valleys, ridges and variety on the fitted window only. Drainage, water, banks, novelty, production-field and final terrain acceptance were explicitly NOT granted by that reply and remain open gates.

Saved-surface checks (owner-run, read-only) on receiving_join_fit_20261108_r5: the 9,725 below-spill cells form 464 depression components, every one an exact level pool, 391 connected at all 17 represented stages; total capacity 12.03 M m3, maximum depth 10.54 m, against 27.94 m on the diagnosed attempt-6 surface. Observed kansas_west bank sections, shifted by the composition datum (-477.286 m), contain the fitted water line on 389 of 394 course nodes with median max-bank margins 33.3 m left / 36.5 m right; the five non-contained nodes are the last five at the open downstream footprint boundary, the already-recorded not-an-outlet end, not an interior failure. The fitted course descends 15.43 m over 11.440 km (1.35 mm/m); 38 sub-1 mm/m reaches total 1,324 m (longest 95.7 m). 157 adverse steps at the 29 m bank-node sampling reflect bilinear interpolation across fitted detail; the 38,075-edge course constraint graph itself descends exactly, as held. Repetition: no source is used twice in the arrangement; against each of the six mapped sources the fitted window is nowhere an exact copy (largest connected 1 cm datum-removed patch 118 cells of 84,114 owned; georgia_plain and nebraska_loess datum-removed RMS 34.4/37.4 m).

Flat-reach/water interpretation, closing the actual-forcing and actual-routing gaps the 7 November qualification left open for THIS window: the approved frozen climate (air2d 20260922_v4_r69_sth, precip 20260922_v8_sth, loader-verified hashes) was bound to the window cells by the accepted L8 native convention (bilinear corner blend, 50 m elevation bands, 6.5 K/km lapse, H.bucket 15 years; 36 combos; window means: precipitation 978 mm/yr, runoff 45.8 mm/yr), accumulated on the saved r5 receiver graph (no stray pits; 874,933 m3/yr leaves across the open window edge), and solved per component with the qualified transient level-pool kernel (d05a9d7f...) on the measured stage-storage curves, sill at the measured spill, outlet width from sill contacts, legacy 1.7 weir coefficient, to periodicity. Result: 279 seasonal, 112 perennial-spilling, 0 dry, 0 closed-perennial; no component exceeds its verified stage coverage; total perennial mean wet area 0.333 km2. 45 components touch the authored course (5 perennial-spilling). Drainage disposition of the 687 raw internal terminals: transient and seasonal storage on a near-flat receiving plain under approved forcing, with every solved pool passing water onward; none behaves as a closed terminal lake or a defect-like dry pit. The 73 multi-part-stage components need a pool-merge hierarchy before their water can be solved; outlet site/class calibration, onward receiving continuation beyond the footprint end, sheet-scale novelty and production-field qualification of the plains producer beyond this window all remain open. This is disposition and interpretation evidence; pond, lake and drainage acceptance stay with the author and the scientific gates.

No terrain attempt, layout, installation, Earth-gap reconstruction or temporary-course work; all accepted artifacts remain hash-exact. Charges: 32.11 s owned across two read-only check runs; attempts stay 7/14, layouts 91/101.
'''
with plan.open('ab') as f:f.write(entry.encode('utf-8')+b'Close checkpoint: '+json.dumps(summary).encode()+b'\n')
after=plan.open('rb').read().count(b'\r\n');assert after==498,(before,after)
print(json.dumps(summary,indent=2))
