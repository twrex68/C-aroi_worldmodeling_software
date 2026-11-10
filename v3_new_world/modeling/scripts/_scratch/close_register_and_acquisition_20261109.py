"""Close the register binding and the widened-trio acquisition in the records.
REUSE CHECK: this session's close conventions plus two owner receipts (the
r1 bound refusal, with its completed metadata round, and the completed r2).
Preserve all owners, counters and prior fields; no cap or attempt amendment.
Work-record append is binary with LF; the plan file's CRLF count stays 498.
"""
from pathlib import Path
import json,hashlib,datetime,shutil
root=Path(__file__).resolve().parents[4];s=root/'v3_new_world/modeling/scripts';ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';evd=root/'ChatGPT/world_model/evidence'
out=ev/'register_acquisition_close_20261109';out.mkdir();ip=out/'RETENTION.json'
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,j):Path(p).write_text(json.dumps(j,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
lp=ev/'repair25_approved_cycle_20261101.json';rp=root/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp);ret=read(rp)
assert j['candidate_attempts_used']==7 and len(j['owners'])==344 and j['status']=='ROSTER_APPROVED_ACQUISITION_ROUND_RELEASED'
docs=['CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md']
files=set()
for i,path in enumerate([lp,rp]+[root/p for p in docs]):
 q=out/('before_close_%d_'%i+Path(path).name);shutil.copy2(path,q);files.add(q)
stems=['trio_widened_acquisition_20261109_owner','trio_widened_acquisition_20261109_owner_r2']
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
for d in (ev/'trio_widened_acquisition_20261109',ev/'trio_widened_acquisition_20261109_r2',ev/'_w_twa_20261109',ev/'_w_twa2_20261109',evd/'source_register_snapshot_20261109'):
 files.update(q for q in d.rglob('*') if q.is_file())
files.update([s/'_scratch/trio_widened_acquisition_20261109.py',s/'_scratch/trio_widened_acquisition_20261109_r2.py',s/'_scratch/close_register_and_acquisition_20261109.py'])
prior=set()
for path in j['new_payload_inventories']:
 if Path(path).is_file():prior.update(str(Path(x['path']).resolve()) for x in read(path).get('files',[]))
files={p2 for p2 in files if str(p2.resolve()) not in prior}
rb=read(ev/'trio_widened_acquisition_20261109_r2/READBACK.json')
assert rb['status']=='TRIO_WIDENED_RAW_DISCOVERY_COMPLETE_NOT_QUALIFICATION'
snap=evd/'source_register_snapshot_20261109/register_cearoi_references.md'
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
status='TRIO_WIDENED_ACQUIRED_QUALIFICATION_NEXT'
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
rj=rc['receiving_join_20261108'];rj['status']='TRIO_WIDENED_ACQUIRED'
rj['register_binding_20261109']=dict(
 author_instruction_verbatim='remember this reference as you research and categorize types and districts.',
 register='https://docs.google.com/document/d/1O8O5Lqu1HDhhRYF4iR6n4nOtc8lP4601ff8SH-ZaBGg',title='Cearoi references',
 access='read in full through the session Google Drive connector; plain web fetch returns HTTP 401, which was the 9 Nov audit TA-018 access gap, now closed by the connector route',
 snapshot=str(snap),snapshot_sha256=sha(snap),
 note='the register’s 6-12-reference phrasing predates the 9 Nov 7-15 per-district-category law, which governs; the register is the consultation source for type/district categorization and lists providers well beyond the current roster (Canada HRDEM, Norway, Switzerland, Netherlands, Brazil, South Africa, OpenTopography)')
rj['trio_widened_acquisition_20261109']=dict(
 readback=str(ev/'trio_widened_acquisition_20261109_r2/READBACK.json'),
 raw_extent_km=54,approved_mask_half_km=25,effective_export_m_per_px=rb['effective_export_m_per_px'],prior_effective_m_per_px=rb['prior_effective_m_per_px'],
 download_bytes=rb['download_bytes'],
 r1_note='r1 completed its metadata round, then the DEM campaign was refused by the downloader’s own 700 MB bound (768 requested); no DEM bytes moved; receipt retained and charged',
 border_context='the 54 km windows and widened imagery are the adjacency-law border-context capture zones; border sets are produced at qualification',
 next='retained-grid rebuild and per-source qualification with border capture and exclusion masks (confirm plates to the author), in parallel with the seven-candidate discovery rounds')
j['written_utc']=now
q=out/'QUALIFICATION.json';save(q,dict(status=status,owner_rows=owners,all_owners=len(j['owners']),seconds_this_close=used,remaining_seconds=j['new_execution_seconds_remaining'],replacement_remaining_seconds=cl['owned_seconds_remaining'],layouts_used=cl['comparison_layouts_used_cumulative'],terrain_attempts_used=7,new_author_decision=None));files.add(q)
rows=[dict(path=str(p2),bytes=p2.stat().st_size,sha256=sha(p2)) for p2 in sorted(files)];payload=sum(x['bytes'] for x in rows)
inv=dict(schema='scoped-new-payload-inventory-v1',written_utc=now,files=rows,payload_bytes_excluding_inventory=payload,inventory_bytes=0,new_payload_bytes=payload,new_file_count=len(rows)+1,excluded='Existing accepted data and ledger/document rewrites; the register snapshot, both acquisition rounds (payload archives included), scripts, receipts and snapshots counted.')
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
pointer=f'**9 November (register + acquisition) – THE REGISTER IS BOUND AND SNAPSHOTTED; THE WIDENED TRIO IS ACQUIRED.** The author bound the living register ("Cearoi references", the Google Doc) as the consultation source for type/district categorization; it reads in full through the Drive connector (closing the audit’s TA-018 access gap; web fetch 401s) and is snapshotted with sha {rj["register_binding_20261109"]["snapshot_sha256"][:16]}... Its 6-12 phrasing predates the 7-15 per-category law, which governs. The released acquisition ran: 54 km raw context for nebraska_loess, kansas_west and georgia_plain (201.4 MB DEM + 30.4 MB imagery; effective export support 13.18 m/px against 9.77 previously, recorded for qualification; the windows double as adjacency border-context capture). r1’s DEM campaign was refused by the downloader’s own 700 MB bound and is retained/charged; r2 completed. Charges {used:.2f} s owned; replacement clock {cl["owned_seconds_remaining"]:.2f} s; attempts 7/14, layouts {cl["comparison_layouts_used_cumulative"]}/101. NEXT: retained-grid rebuild and per-source qualification with border capture (confirm plates), plus the seven-candidate discovery rounds.'
for rel in docs:
 path=root/rel;b=path.open('rb').read();term=b'\r\n' if b.split(b'\n',1)[0].endswith(b'\r') else b'\n'
 with path.open('wb') as f:f.write(pointer.encode('utf-8')+term+b);f.flush()
summary=dict(owners=len(j['owners']),seconds_this_close=used,replacement_remaining=cl['owned_seconds_remaining'],new_bytes=inv['new_payload_bytes'],new_files=inv['new_file_count'],since_audit_bytes=ret['new_payload_bytes_since_audit'],free_disk_bytes=free)
plan=root/'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md';before=plan.open('rb').read().count(b'\r\n');assert before==498
entry='''
### 9 November (register + acquisition) – the register bound; the widened trio acquired
The author bound the living reference register ("Cearoi references", docs.google.com/document/d/1O8O5Lqu1HDhhRYF4iR6n4nOtc8lP4601ff8SH-ZaBGg) as the standing consultation source while researching and categorizing terrain types and districts. The document reads in full through the session’s Google Drive connector, which closes the 9 November audit’s TA-018 access gap (plain web fetch returns HTTP 401; the route is recorded in session memory). A dated snapshot is preserved under evidence/source_register_snapshot_20261109 with its hash in the ledger; the register’s "6-12-reference contract" phrasing predates the same-day 7-15 per-district-category law, which governs. The register also lists qualified-provider programs well beyond the current roster (Canada HRDEM, Norway Kartverket, Switzerland swissALTI3D, Netherlands AHN, Brazil GeoSGB context, South Africa NGI standards, OpenTopography), which future category rosters should consult first.

On the author’s "yes start", the released acquisition round began with the lowest-risk campaign: the qualified US trio at 54 km raw context each (serving the approved +-25 km masks with margin; the same windows and widened WELD imagery are the adjacency law’s border-context capture zones). The r1 run completed its metadata round and was then refused by the downloader’s own 700 MB campaign bound (768 MB requested); nothing was downloaded for the DEM campaign, and the receipt is retained and charged. r2 fetched fresh staged exports (the r1 links could have expired server-side) and completed: 201.4 MB of DEM payloads and 30.4 MB of imagery across nebraska_loess, kansas_west and georgia_plain. The effective export support coarsens from about 9.77 to 13.18 m per pixel at the wider extent; that is recorded honestly for the qualification round against the 25 m retained target rather than assumed adequate. Two owner receipts (112.63 s); no eligibility, mask, terrain attempt or admission. Next in the released order: the retained-grid rebuild and per-source qualification with border-context capture and exclusion masks (confirm plates to the author), alongside the seven-candidate global discovery rounds.
'''
with plan.open('ab') as f:f.write(entry.encode('utf-8')+b'Close checkpoint: '+json.dumps(summary).encode()+b'\n')
after=plan.open('rb').read().count(b'\r\n');assert after==498,(before,after)
print(json.dumps(summary,indent=2))
