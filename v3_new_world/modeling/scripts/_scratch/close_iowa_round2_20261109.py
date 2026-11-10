"""Close iowa acquisition round 2.
REUSE CHECK: this session's close conventions. Two owner receipts (the
too-strict-assertion failure and the r2 success) plus three unowned failed
launches that died before the owner started (POSIX PYTHONPATH, relative
executable, relative owned paths; each about a second, charged as 3 s).
Preserve all owners, counters and prior fields; no cap or attempt amendment.
Work-record append binary LF; CRLF 498.
"""
from pathlib import Path
import json,hashlib,datetime,shutil
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';evd=root/'ChatGPT/world_model/evidence'
out=ev/'iowa_round2_close_20261109';out.mkdir();ip=out/'RETENTION.json'
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,j):Path(p).write_text(json.dumps(j,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
lp=ev/'repair25_approved_cycle_20261101.json';rp=root/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp);ret=read(rp)
assert j['candidate_attempts_used']==7 and len(j['owners'])==351 and j['status']=='TRIO_QUALIFIED_EVIDENCE_BRIEF_PRESENTED'
docs=['CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md']
files=set()
for i,path in enumerate([lp,rp]+[root/p for p in docs]):
 q=out/('before_close_%d_'%i+Path(path).name);shutil.copy2(path,q);files.add(q)
stems=['iowa_round2_acquisition_20261109_owner','iowa_round2_acquisition_20261109_owner_r2']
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
UNOWNED=3.0
j['unowned_failed_launch_seconds']=j.get('unowned_failed_launch_seconds',0)+UNOWNED;used+=UNOWNED
files.add(root/'v3_new_world/modeling/scripts/_scratch/iowa_round2_acquisition_20261109.py')
files.add(root/'v3_new_world/modeling/scripts/_scratch/close_iowa_round2_20261109.py')
prior=set()
for path in j['new_payload_inventories']:
 if Path(path).is_file():prior.update(str(Path(x['path']).resolve()) for x in read(path).get('files',[]))
files={p2 for p2 in files if str(p2.resolve()) not in prior}
rb=read(ev/'iowa_round2_acquisition_20261109/READBACK.json')
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
status='IOWA_ROUND2_ACQUIRED_NOT_QUALIFIED'
j['status']=status;j['active_owner_report']=None
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds']
j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp=j['production_focused_plan_20261106'];fp['status']=status;fp['charged_seconds_this_cycle']+=used;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+used,2)
cl['owned_seconds_remaining']=round(cl['owned_seconds_remaining']-used,2)
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+used,2)
al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-used,2)
ca=fp['connected_adaptation'];rc=ca['receiving_correction'];ca['status']=status;rc['status']=status
rj=rc['receiving_join_20261108']
rj['iowa_round2_20261109']=dict(readback=str(ev/'iowa_round2_acquisition_20261109/READBACK.json'),
 diagnosis='the ImageServer ignores a bbox parameter when objectIds is set, so round 1 validated tile n41w097 (nebraska’s locked rule) and exported empty over 94.2W; round 2 queried by geometry envelope and locked iowa’s own seamless tiles',
 locked=dict(tiles=rb['tiles'],raster_ids=rb['locked_raster_ids'],datum=rb['vertical_datum'],low_ps_m=rb['low_ps_m']),
 dem=dict(bytes=rb['dem_bytes'],effective_export_m_per_px=rb['effective_export_m_per_px'],archive_sha256=rb['dem_archive_sha256'],member_sha256=rb['dem_member_sha256']),
 higher_resolution_note='the catalogue also holds 1/9-arc-second ned19 (2008, 3.4 m) tiles and the 2020 Iowa LiDAR DTM projects IA_SouthCentral_2020_D20 and IA_WesternIA_2020_D21 at 1 m over the whole bbox: candidates for the bare-earth DTM preference at qualification; recorded, not acquired',
 note='the locked set carries two rasters per tile name (base and overview LowPS); the mosaic result is judged at the grid-rebuild readback with the trio method; round-1 imagery is reused',
 failures='one owner failure (the catalogue returned high-resolution products the too-strict assertion rejected; fixed by locking the seamless tiles and recording the rest) and three unowned failed launches that died before the owner started (a POSIX-style PYTHONPATH, a relative executable, relative owned paths; about 1 s each, charged as 3 s); the failed run’s partial fetch directories were removed before the rerun, its receipt retained')
j['written_utc']=now
q=out/'ROUND.json';save(q,dict(status=status,owner_rows=owners,all_owners=len(j['owners']),seconds_this_close=used,unowned_failed_launch_seconds_added=UNOWNED,remaining_seconds=j['new_execution_seconds_remaining'],replacement_remaining_seconds=cl['owned_seconds_remaining'],layouts_used=cl['comparison_layouts_used_cumulative'],terrain_attempts_used=7));files.add(q)
rows=[dict(path=str(p2),bytes=p2.stat().st_size,sha256=sha(p2)) for p2 in sorted(files)];payload=sum(x['bytes'] for x in rows)
inv=dict(schema='scoped-new-payload-inventory-v1',written_utc=now,files=rows,payload_bytes_excluding_inventory=payload,inventory_bytes=0,new_payload_bytes=payload,new_file_count=len(rows)+1,excluded='Existing accepted data and ledger/document rewrites; the iowa round-2 payloads, receipts, scripts and snapshots counted; the failed run’s removed partials are not on disk.')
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
pointer=f'**9 November (iowa round 2) – IOWA ACQUIRED WITH ITS OWN LOCKED TILES.** Round 1’s empty export is diagnosed: the ImageServer ignores a bbox when objectIds is set, so the locked nebraska rule validated tile n41w097 and rendered nothing over 94.2W. Round 2 queried by geometry envelope, locked iowa’s four seamless 1/3-arc-second tiles (NAVD 88) and acquired a 64 MB DEM at 9.77 m/px (raw, NOT qualified); the catalogue also holds 2008 ned19 3.4 m tiles and 2020 Iowa LiDAR 1 m DTM projects over the whole bbox, recorded as bare-earth candidates for qualification. One owner failure (a too-strict tile assertion) and three unowned failed launches are retained and charged ({used:.2f} s total). Replacement clock {cl["owned_seconds_remaining"]:.2f} s; attempts 7/14, layouts {cl["comparison_layouts_used_cumulative"]}/101.'
for rel in docs:
 path=root/rel;b=path.open('rb').read();term=b'\r\n' if b.split(b'\n',1)[0].endswith(b'\r') else b'\n'
 with path.open('wb') as f:f.write(pointer.encode('utf-8')+term+b);f.flush()
summary=dict(owners=len(j['owners']),seconds_this_close=used,replacement_remaining=cl['owned_seconds_remaining'],new_bytes=inv['new_payload_bytes'],new_files=inv['new_file_count'],free_disk_bytes=free)
plan=root/'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md';before=plan.open('rb').read().count(b'\r\n');assert before==498
entry='''
### 9 November (iowa round 2) – iowa acquired with its own locked tiles
Round 1’s empty iowa export is fully diagnosed: the USGS ImageServer ignores a bbox parameter when objectIds is set, so the locked nebraska URLs (objectIds / lockRasterIds for tile n41w097 at 96-97W) “confirmed coverage” for the wrong tile and the export rendered nothing over 94.2W. Round 2 queried the catalogue by a proper geometry envelope with no objectIds, found the four predicted seamless 1/3-arc-second tiles (n41w094, n41w095, n42w094, n42w095; NAVD 88) plus higher-resolution products, locked the seamless tiles for like-for-like support with the other locked neighborhoods, and acquired a 64 MB DEM at 9.77 m/px effective export. The higher-resolution products are recorded, not acquired: 2008 ned19 1/9-arc-second (3.4 m) tiles and the 2020 Iowa LiDAR 1 m DTM projects IA_SouthCentral_2020_D20 and IA_WesternIA_2020_D21 covering the whole bbox, strong candidates for the bare-earth DTM preference at qualification. One owner failure (the catalogue’s extra products tripped a too-strict tile assertion; the rerun locks seamless tiles and records the rest) and three unowned failed launches that died before the owner started (a POSIX-style PYTHONPATH, a relative executable, relative owned paths) are retained and charged. Raw acquisition only: grid rebuild, qualification, imagery screening and the confirm plate precede any eligibility; no attempt, no layout, no physical step.
'''
with plan.open('ab') as f:f.write(entry.encode('utf-8')+b'Close checkpoint: '+json.dumps(summary).encode()+b'\n')
after=plan.open('rb').read().count(b'\r\n');assert after==498,(before,after)
print(json.dumps(summary,indent=2))
