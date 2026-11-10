"""Register the author's first-build target map in the ledger and records.
REUSE CHECK: close conventions of close_unit1_preconditions_20261109 plus
one owner receipt (the registration run). The P2 receiving-water reading is
CORRECTED by the author's drawn boundaries: the terminal falls in the PALAN
SEA region, not Kunis. Preserve all owners, counters and prior fields; no
cap or attempt amendment. Work-record append is binary with LF; CRLF 498.
"""
from pathlib import Path
import json,hashlib,datetime,shutil
root=Path(__file__).resolve().parents[4];s=root/'v3_new_world/modeling/scripts';ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';evd=root/'ChatGPT/world_model/evidence'
out=ev/'first_build_target_close_20261109';out.mkdir();ip=out/'RETENTION.json'
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,j):Path(p).write_text(json.dumps(j,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
lp=ev/'repair25_approved_cycle_20261101.json';rp=root/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp);ret=read(rp)
assert j['candidate_attempts_used']==7 and len(j['owners'])==341 and j['status']=='UNIT1_AWAITING_BANK_EXPANSION_DECISION'
docs=['CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md']
files=set()
for i,path in enumerate([lp,rp]+[root/p for p in docs]):
 q=out/('before_close_%d_'%i+Path(path).name);shutil.copy2(path,q);files.add(q)
stem='first_build_target_registration_20261109_owner'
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
for d in (ev/'first_build_target_registration_20261109',ev/'_w_fbt_20261109'):
 files.update(q for q in d.rglob('*') if q.is_file())
img=root/'Review/Cearoi reference images/first build target boundaries 2026-11-09.webp'
files.update([img,s/'_scratch/first_build_target_registration_20261109.py',s/'_scratch/close_first_build_target_20261109.py'])
prior=set()
for path in j['new_payload_inventories']:
 if Path(path).is_file():prior.update(str(Path(x['path']).resolve()) for x in read(path).get('files',[]))
files={p2 for p2 in files if str(p2.resolve()) not in prior}
rb=read(ev/'first_build_target_registration_20261109/READBACK.json')
assert rb['terminal_shares_region_with']==['Palan Sea'] and rb['registration']['land_iou']>0.9
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
status='FIRST_BUILD_TARGET_REGISTERED_BANK_EXPANSION_DECISION_OPEN'
j['status']=status;j['active_owner_report']=None;j['field_review_pending']=False
j['pending_decision']='Prepare the LP-E024 bank-expansion proposal (candidate footprints for your mask approval) so unit-1 seed preparation can compose the basin; the first-build target and its water boundaries are now registered from your 9 Nov map.'
fp=j['production_focused_plan_20261106'];fp['status']=status;fp['charged_seconds_this_cycle']+=used;fp['execution_remaining_seconds']=j['new_owned_seconds_cap']-(j['new_owned_seconds']+j['unowned_failed_launch_seconds'])
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds']
j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+used,2)
cl['owned_seconds_remaining']=round(cl['owned_seconds_remaining']-used,2)
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+used,2)
al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-used,2)
ca=fp['connected_adaptation'];rc=ca['receiving_correction'];ca['status']=status;rc['status']=status
rj=rc['receiving_join_20261108'];rj['status']='FIRST_BUILD_TARGET_REGISTERED'
rj['first_build_target_20261109']=dict(
 image='Review/Cearoi reference images/first build target boundaries 2026-11-09.webp',image_sha256=rb['image_sha256'],
 author_statement=rb['author_statement'],
 registration=dict(land_iou=rb['registration']['land_iou'],world_window_px=rb['registration']['world_window_px'],lon_range=rb['registration']['lon_range'],lat_range=rb['registration']['lat_range']),
 waters_marked=['Iridescent Sea','Runiric Ocean','Palan Sea','Kunis sea','Cyeras Sea','Libera Sea','Jenti Ocean','Minith Strait','Carrand Sea'],
 marine_extent='The drawn red boundaries define the first-build waters; this answers the 8 Nov marine-scope extent question as evidence. Native-shore polygon snapping and bathymetry spacing remain open.',
 readback=str(ev/'first_build_target_registration_20261109/READBACK.json'))
rj['p2_receiving_water_corrected_20261109']=dict(
 previous_reading='W-SEA-KUNIS (Kunis Sea), from the P1c/P1d/P1e closure longitudes alone',
 corrected_reading='PALAN SEA: under the author’s drawn boundaries, the unit-1 river terminal (34.265 N, 85.082 E) flood-fills to the same sealed water region as the Palan Sea label; the Kunis label region lies near 79 E, 12 S, separated by the drawn island-chain boundary',
 evidence=str(ev/'first_build_target_registration_20261109/READBACK.json'),
 note='Geometry from the author’s own 9 Nov target map replaces the earlier inference; the naming stands as registered evidence unless the author objects. Polygon freezing remains open.')
j['written_utc']=now
q=out/'QUALIFICATION.json';save(q,dict(status=status,owner_row=row,all_owners=len(j['owners']),seconds_this_close=used,remaining_seconds=j['new_execution_seconds_remaining'],replacement_remaining_seconds=cl['owned_seconds_remaining'],layouts_used=91,terrain_attempts_used=7,terminal_water='Palan Sea',new_author_decision='bank-expansion proposal go-ahead'));files.add(q)
rows=[dict(path=str(p2),bytes=p2.stat().st_size,sha256=sha(p2)) for p2 in sorted(files)];payload=sum(x['bytes'] for x in rows)
inv=dict(schema='scoped-new-payload-inventory-v1',written_utc=now,files=rows,payload_bytes_excluding_inventory=payload,inventory_bytes=0,new_payload_bytes=payload,new_file_count=len(rows)+1,excluded='Existing accepted data and ledger/document rewrites; the authored image copy, registration evidence, scripts and snapshots counted.')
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
pointer=f'**9 November (target map) – THE FIRST-BUILD TARGET IS AUTHORED AND REGISTERED; THE RECEIVING WATER IS THE PALAN SEA.** The author supplied the target map ("this image has lishan, palantine, ulthwain, and arisca marked with the boundaries of the oceans and seas around them. this is the target for the first build."), preserved as Review/Cearoi reference images/first build target boundaries 2026-11-09.webp (sha {rb["image_sha256"][:16]}...). Registered to the world frame by land-mask correlation (IoU 0.944) on the exact P1b affine; the red strokes seal the water regions. CORRECTION to the P2 reading: the unit-1 river terminal (34.265 N, 85.082 E) falls in the PALAN SEA region, not Kunis; the Kunis label sits near 79 E, 12 S behind the drawn island-chain boundary. The drawn boundaries answer the 8 Nov marine-extent question as evidence (Libera, Kunis, Palan, Cyeras, Jenti, Iridescent, Runiric, Minith Strait, Carrand); polygon snapping and bathymetry spacing stay open. Charges {used:.2f} s owned; replacement clock {cl["owned_seconds_remaining"]:.2f} s; attempts 7/14, layouts 91/101. OPEN: the bank-expansion proposal go-ahead for unit-1 seed preparation. Evidence: LP_R04_20261025/first_build_target_registration_20261109.'
for rel in docs:
 path=root/rel;b=path.open('rb').read();term=b'\r\n' if b.split(b'\n',1)[0].endswith(b'\r') else b'\n'
 with path.open('wb') as f:f.write(pointer.encode('utf-8')+term+b);f.flush()
summary=dict(owners=len(j['owners']),seconds_this_close=used,replacement_remaining=cl['owned_seconds_remaining'],new_bytes=inv['new_payload_bytes'],new_files=inv['new_file_count'],free_disk_bytes=free)
plan=root/'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md';before=plan.open('rb').read().count(b'\r\n');assert before==498
entry='''
### 9 November (target map) – the authored first-build target registered; the receiving water corrected to the Palan Sea
The author supplied the first-build target map and the statement, verbatim: "this image has lishan, palantine, ulthwain, and arisca marked with the boundaries of the oceans and seas around them. this is the target for the first build." The image is preserved under Review/Cearoi reference images/ and registered to the world flat frame by land-mask FFT correlation (land IoU 0.944; window spanning longitudes 0.02 to 117.36 E and latitudes 84.35 N to 72.91 S) on the exact P1b world-pixel affine. The red strokes (boundaries and labels) seal the water into regions after a 2 px dilation; nine waters are marked: Iridescent Sea, Runiric Ocean, Palan Sea, Kunis sea, Cyeras Sea, Libera Sea, Jenti Ocean, Minith Strait and the Carrand Sea, with the Minith Strait closed by its two tick strokes into its own region, as drawn.

The decisive correction: the unit-1 river terminal (34.265 N, 85.082 E, the saved monotone-descent endpoint) flood-fills to the same sealed region as the PALAN SEA label, not the Kunis sea, whose label registers near 79 E, 12 S on the far side of the drawn island-chain boundary. The earlier Kunis reading, inferred from the P1c/P1d/P1e closure longitudes alone, was wrong and is superseded by the author’s own drawn geometry; the integrator asked rather than recorded precisely because the footprints were interpretations. The named-receiving-water obligation (complete-support plan, precondition P2) now reads PALAN SEA as registered evidence, standing unless the author objects; native-shore polygon freezing remains open. The drawn boundaries also answer the 8 November marine-scope extent question as evidence: the first-build waters are the regions the author drew, with snapping and the bathymetry spacing decision still to come. One owner receipt; no attempt, no layout, no terrain change; the bank-expansion decision for unit-1 seed preparation remains the open gate.
'''
with plan.open('ab') as f:f.write(entry.encode('utf-8')+b'Close checkpoint: '+json.dumps(summary).encode()+b'\n')
after=plan.open('rb').read().count(b'\r\n');assert after==498,(before,after)
print(json.dumps(summary,indent=2))
