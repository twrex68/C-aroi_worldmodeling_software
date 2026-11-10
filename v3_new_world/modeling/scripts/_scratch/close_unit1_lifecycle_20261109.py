"""Close the unit-1 window lifecycle (GIS readback, chain recovery, comparison
binding) in the ledger and records.
REUSE CHECK: close_chain_proof_20261109 conventions plus four owner receipts
(GIS export r1 refusal and r2, the mid-solve kill and the chain resume).
Preserve all owners, counters and prior fields; no cap or attempt amendment.
Work-record append is binary with LF; the plan file's CRLF count stays 498.
"""
from pathlib import Path
import json,hashlib,datetime,shutil
root=Path(__file__).resolve().parents[4];s=root/'v3_new_world/modeling/scripts';ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';evd=root/'ChatGPT/world_model/evidence'
out=ev/'unit1_lifecycle_close_20261109';out.mkdir();ip=out/'RETENTION.json'
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,j):Path(p).write_text(json.dumps(j,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
lp=ev/'repair25_approved_cycle_20261101.json';rp=root/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp);ret=read(rp)
assert j['candidate_attempts_used']==7 and len(j['owners'])==336 and j['status']=='UNIT1_CHAIN_SLICE_PROVEN_CONTINUATION_OPEN'
docs=['CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md']
files=set()
for i,path in enumerate([lp,rp]+[root/p for p in docs]):
 q=out/('before_close_%d_'%i+Path(path).name);shutil.copy2(path,q);files.add(q)
stems=['receiving_join_gis_export_20261109_owner','receiving_join_gis_export_20261109_owner_r2','receiving_join_chain_recovery_20261109_owner','receiving_join_chain_recovery_20261109_owner_r2']
owners=[];used=0.
for stem in stems:
 p=evd/(stem+'.result.json');r=read(p);start=read(p.with_name(stem+'.start.json'))
 assert r['accounting']['active_processes']==0 and all(Path(x['result'])!=p for x in j['owners'])
 row=dict(result=str(p),seconds=r['elapsed_seconds'],state=r['state'],active_processes=0,peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes'])
 owners.append(row);j['owners'].append(row);j['new_owned_seconds']+=r['elapsed_seconds'];used+=r['elapsed_seconds']
 for suffix in ('.start.json','.result.json','.lock'):
  q=p.with_name(stem+suffix)
  if q.exists():files.add(q)
 for key in ('work','out'):
  if Path(start[key]).is_dir():files.update(q for q in Path(start[key]).rglob('*') if q.is_file())
for rrow in j['owners']:assert read(rrow['result'])['accounting']['active_processes']==0
for d in (ev/'receiving_join_gis_export_20261109',ev/'_w_rjge_20261109',ev/'_w_rjge2_20261109',ev/'receiving_join_chain_recovery_20261109',ev/'_w_rjcr_20261109'):
 files.update(q for q in d.rglob('*') if q.is_file())
files.update([s/'_scratch/receiving_join_gis_export_20261109.py',s/'_scratch/receiving_join_gis_export_tiff_20261109.py',s/'_scratch/close_unit1_lifecycle_20261109.py',root/'ChatGPT/world_model/tests/test_unit1_lifecycle_records.py'])
prior=set()
for path in j['new_payload_inventories']:
 if Path(path).is_file():prior.update(str(Path(x['path']).resolve()) for x in read(path).get('files',[]))
files={p2 for p2 in files if str(p2.resolve()) not in prior}
grb=read(ev/'receiving_join_gis_export_20261109/READBACK.json')
assert grb['export_readback']['values_exact'] is True and grb['source_payload_sha256']=='02e819419b86caad7d6c95c260283fc82a65ce50deb54a1292ae3e63cd31e2b7'
rrb=read(ev/'receiving_join_chain_recovery_20261109/READBACK.json')
assert rrb['regression_match'] is True and rrb['payload_sha256']==grb['source_payload_sha256']
acc=read(ev/'receiving_fit_acceptance_20261109/ACCEPTANCE.json')
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
status='UNIT1_WINDOW_LIFECYCLE_PROVEN_CONTINUATION_OPEN'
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
rj=rc['receiving_join_20261108'];rj['status']='RECEIVING_JOIN_WINDOW_LIFECYCLE_PROVEN'
rj['unit1_lifecycle_20261109']=dict(
 gis_export=dict(readback=str(ev/'receiving_join_gis_export_20261109/READBACK.json'),geotiff_sha256=grb['geotiff_sha256'],values_exact=True,crs_equivalent_sphere_radius_m=10512070.0,transform_exact=True,max_center_coordinate_delta_deg=1.5e-14,valid_cells=213635,nodata_outside_valid=True,note='the window frame is exactly affine in lat/lon; the r1 receipt is a CRS-representation check refusal corrected to a real equivalence test in r2'),
 chain_recovery=dict(readback=str(ev/'receiving_join_chain_recovery_20261109/READBACK.json'),killed_mid_solve_at_s=25.56,failure_receipt='receiving_join_chain_recovery_20261109_owner.result.json (WORKER_FAILURE, stale lock left)',resumed_through_chain=True,bit_identical_to_accepted=True,clean_final_state='no lock, no tmp files'),
 before_after_comparison=dict(numeric='FIT.json on every slice run carries edge error energy 4,001,514.9 to 13,486.6 m2 and soft-profile energy 7,882.8 to 33.8 m2 (before/after), with production weight calibration not admitted',visual=dict(plate=acc['review']['plate'],plate_sha256=acc['review']['plate_sha256'],author_disposition='Yes, retained (2026-11-09); detail retention only, per the recorded scope'),source_gradient_retention='audit-verified RMS ratios 0.8923-0.9944 and correlations 0.8992-0.9963 per source',layouts_spent=0),
 tests='4 lifecycle record regressions plus the fixture-scale chain interruption/resume case; full suite 266 green (one transient host segfault on the first run, green on retry, recorded)',
 remaining='whole-unit (47.43 M cell) shaping, comparison and export; COMPLETE semantics (TA-007); physical-process stages; onward receiving continuation; marine decisions. Window lifecycle evidence only, never qualification, acceptance or launch.')
j['written_utc']=now
q=out/'QUALIFICATION.json';save(q,dict(status=status,owner_rows=owners,all_owners=len(j['owners']),seconds_this_close=used,remaining_seconds=j['new_execution_seconds_remaining'],replacement_remaining_seconds=cl['owned_seconds_remaining'],layouts_used=91,terrain_attempts_used=7,new_author_decision=None));files.add(q)
rows=[dict(path=str(p2),bytes=p2.stat().st_size,sha256=sha(p2)) for p2 in sorted(files)];payload=sum(x['bytes'] for x in rows)
inv=dict(schema='scoped-new-payload-inventory-v1',written_utc=now,files=rows,payload_bytes_excluding_inventory=payload,inventory_bytes=0,new_payload_bytes=payload,new_file_count=len(rows)+1,excluded='Existing accepted data and ledger/document rewrites; the new GIS export, recovery evidence, scripts, tests and close records counted.')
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
pointer=f'**9 November (end of day) – UNIT-1 WINDOW LIFECYCLE PROVEN THROUGH THE CHAIN.** GIS export: the accepted fitted window exported as a GeoTIFF on the frozen Cearoi geographic datum (exact affine; the frame is exactly affine in lat/lon) and independently read back: values bit-exact on all 213,635 valid cells (nodata elsewhere), CRS equivalent (sphere radius 10,512,070 m exact), transform exact, pixel-center coordinates to 1.5e-14 deg; the r1 receipt is a corrected CRS-representation check. Chain recovery: the chain-invoked slice was killed mid-solve at 25.56 s (WORKER_FAILURE receipt, stale lock left) and resumed through the chain, reproducing the accepted attempt-7 payload BIT FOR BIT with a clean final state. Before/after: numeric energies in every FIT.json; the visual disposition is the author-accepted 9 Nov r2 plate (bound by sha); 0 new layouts. 4 lifecycle record regressions + the fixture chain interruption test; suite 266 green (one transient host segfault, green on retry). Charges {used:.2f} s owned; replacement clock {cl["owned_seconds_remaining"]:.2f} s; attempts 7/14, layouts 91/101. Whole-unit lifecycle, COMPLETE semantics, physical stages, receiving continuation and marine decisions stay open. Evidence: LP_R04_20261025/receiving_join_gis_export_20261109, .../receiving_join_chain_recovery_20261109.'
for rel in docs:
 path=root/rel;b=path.open('rb').read();term=b'\r\n' if b.split(b'\n',1)[0].endswith(b'\r') else b'\n'
 with path.open('wb') as f:f.write(pointer.encode('utf-8')+term+b);f.flush()
summary=dict(owners=len(j['owners']),seconds_this_close=used,replacement_remaining=cl['owned_seconds_remaining'],new_bytes=inv['new_payload_bytes'],new_files=inv['new_file_count'],since_audit_bytes=ret['new_payload_bytes_since_audit'],free_disk_bytes=free)
plan=root/'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md';before=plan.open('rb').read().count(b'\r\n');assert before==498
entry='''
### 9 November (end of day) – the unit-1 window lifecycle proven through the chain
On the author’s "Yes, lifecycle", the three unexercised lifecycle pieces were proven on the accepted window, all bound to the attempt-7 payload identity.

GIS export and independent readback: the production frame is exactly affine in latitude and longitude over the window (uniform per-row and per-column degree steps; residual under 1e-9 deg against cearoi_s12_sheet_geom_v3), so the accepted fitted surface was exported as a float64 GeoTIFF on the frozen pilot grid/datum (crs_adapter_v2 geographic CRS; sphere radius 10,512,070 m) with NaN nodata outside the fitted valid mask, never representing unowned terrain as data. Reopening the saved raster: values bit-exact on all 213,635 valid cells, transform exact, CRS equivalent (pyproj equality on the reread WKT with exact sphere radii; the GDAL WKT round trip changes representation only, which the first r1 receipt refused before the check was corrected), and pixel-center coordinates match the frame geometry to 1.5e-14 deg. Chain-scope interruption recovery on the real case: the chain-invoked slice was killed mid-solve at 25.56 s (preserved WORKER_FAILURE receipt; the output held only a stale lock and a work checkpoint), refused a bare relaunch, and resumed through the chain’s --resume, reproducing the accepted payload bit for bit with a clean final state (no lock, no temp files). Before/after comparison: the numeric measurements ride in every slice FIT.json (edge error energy 4,001,514.9 to 13,486.6; soft-profile energy 7,882.8 to 33.8; production weight calibration not admitted), and the recorded visual disposition is the author’s 9 Nov acceptance of the r2 plate, bound by its sha256; no new comparison layout was spent.

Four lifecycle record regressions bind the committed evidence (identities, gates, receipts) and the fixture-scale chain interruption/resume case joins the v62 tests; the full suite is 266 green (the first run died in a transient host segfault, the known i9-14900F instability, and passed clean on retry; recorded, not hidden). Charges: 80.92 s owned across four receipts (the 1.52 s r1 CRS-check refusal included); attempts stay 7/14, layouts 91/101. Still open toward the first proof: the whole-unit (47.43 M cell) shaping/comparison/export lifecycle, COMPLETE semantics (TA-007), physical-process stages, the onward receiving continuation past the open footprint end, and the W-SEA-LIBERA / W-SEA-KUNIS / shelf marine decisions. Window lifecycle evidence only: never qualification, terrain acceptance or launch authority.
'''
with plan.open('ab') as f:f.write(entry.encode('utf-8')+b'Close checkpoint: '+json.dumps(summary).encode()+b'\n')
after=plan.open('rb').read().count(b'\r\n');assert after==498,(before,after)
print(json.dumps(summary,indent=2))
