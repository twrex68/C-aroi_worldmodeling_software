"""Close the widened readback, discovery round 1 and the assembly brief.
REUSE CHECK: this session's close conventions; five owner receipts (readback
r1 rasterio-missing, r2 sampler-bound refusal, r3 out-dir collision, r4
success; discovery round 1), the dem-anchors v9 capacity patcher, and the
terrain reference assembly brief. Preserve all owners, counters and prior
fields; no cap or attempt amendment. Work-record append binary LF; CRLF 498.
"""
from pathlib import Path
import json,hashlib,datetime,shutil
root=Path(__file__).resolve().parents[4];s=root/'v3_new_world/modeling/scripts';ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';evd=root/'ChatGPT/world_model/evidence'
out=ev/'qualification_block_close_20261109';out.mkdir();ip=out/'RETENTION.json'
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,j):Path(p).write_text(json.dumps(j,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
lp=ev/'repair25_approved_cycle_20261101.json';rp=root/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp);ret=read(rp)
assert j['candidate_attempts_used']==7 and len(j['owners'])==346 and j['status']=='TRIO_WIDENED_ACQUIRED_QUALIFICATION_NEXT'
docs=['CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md']
files=set()
for i,path in enumerate([lp,rp]+[root/p for p in docs]):
 q=out/('before_close_%d_'%i+Path(path).name);shutil.copy2(path,q);files.add(q)
stems=['trio_widened_readback_20261109_owner','trio_widened_readback_20261109_owner_r2','trio_widened_readback_20261109_owner_r3','trio_widened_readback_20261109_owner_r4','candidate_discovery_20261109_owner']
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
for d in (ev/'trio_widened_readback_20261109',ev/'_w_twr_20261109_keep',ev/'_w_twr2_20261109',ev/'_w_twr4_20261109',ev/'candidate_discovery_20261109',ev/'_w_cd1_20261109'):
 if d.is_dir():files.update(q for q in d.rglob('*') if q.is_file())
brief=root/'ChatGPT/world_model/TERRAIN_REFERENCE_ASSEMBLY_BRIEF_2026-11-09.md'
files.update([brief,s/'c1_dem_anchors_v9.py',s/'_s12_patchers/make_dem_anchors_v9.py',s/'_scratch/trio_widened_readback_20261109.py',s/'_scratch/candidate_discovery_20261109.py',s/'_scratch/close_qualification_block_20261109.py'])
prior=set()
for path in j['new_payload_inventories']:
 if Path(path).is_file():prior.update(str(Path(x['path']).resolve()) for x in read(path).get('files',[]))
files={p2 for p2 in files if str(p2.resolve()) not in prior}
rb=read(ev/'trio_widened_readback_20261109/READBACK.json')
cd=read(ev/'candidate_discovery_20261109/READBACK.json')
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
status='TRIO_QUALIFIED_EVIDENCE_BRIEF_PRESENTED'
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
rj=rc['receiving_join_20261108'];rj['status']='TRIO_QUALIFIED_EVIDENCE_RECORDED'
rj['trio_widened_readback_20261109']=dict(readback=str(ev/'trio_widened_readback_20261109/READBACK.json'),
 results={r['id']:dict(overlap_rms_m=r['old_overlap']['rms_m'],overlap_max_m=r['old_overlap']['max_m'],texture_ratio=r['old_overlap']['texture_ratio_new_over_old'],ring_relief_range_m=r['border_context']['relief_range_m']) for r in rb['references']},
 verdict='the 50 km widened grids agree with the approved 38 km context to 3-4 cm RMS and retain 99.6 percent texture despite the 13.18 m/px export; border-ring statistics captured for the adjacency law; exclusion masks and the confirm plate remain the next qualification step',
 sampler='c1_dem_anchors_v9 (patcher make_dem_anchors_v9): the v8 bounded-support capacity constant raised from 3,000,000 to 13,000,000 cells for the approved 50 km views; an implementation capacity bound, not a scientific gate; all other functions bit-identical; v8-legal requests behave identically',
 failures='r1 ran under an interpreter without rasterio (the readback line runs under the GIS pilot venv, as on 5 Nov); r2 hit the v8 capacity bound; r3 collided with the out directory r2 left behind; all retained and charged')
rj['candidate_discovery_round1_20261109']=dict(readback=str(ev/'candidate_discovery_20261109/READBACK.json'),
 iowa='ACQUIRED payloads are an EMPTY tiled TIFF (8,998 bytes): the locked export URLs carry per-neighborhood mosaic rules, so nebraska’s rule renders nothing over iowa; retained as a failure; round 2 builds the iowa export with raster IDs locked from its own catalogue (coverage confirmed true)',
 probes={k:v['status'] for k,v in cd['results']['probes'].items()},
 note='four providers reachable (LINZ, ELVIS, IGN FR, EA UK); the Poland WCS capabilities call and the GSI landing failed and are retained; their protocols get their own rounds')
rj['assembly_brief_20261109']=dict(document='ChatGPT/world_model/TERRAIN_REFERENCE_ASSEMBLY_BRIEF_2026-11-09.md',sha256=sha(brief),
 purpose='the author-requested handoff brief: 12 terrain types with proposed district categories, demand tallies from the 105-instance inventory, provider families per category with explicit gaps, and the 7-15 global sampling instructions under the 9 Nov laws; category splits per type still need the author’s confirmation batch by batch')
j['written_utc']=now
q=out/'QUALIFICATION.json';save(q,dict(status=status,owner_rows=owners,all_owners=len(j['owners']),seconds_this_close=used,remaining_seconds=j['new_execution_seconds_remaining'],replacement_remaining_seconds=cl['owned_seconds_remaining'],layouts_used=cl['comparison_layouts_used_cumulative'],terrain_attempts_used=7,new_author_decision='assembly-session start and category-split confirmations'));files.add(q)
rows=[dict(path=str(p2),bytes=p2.stat().st_size,sha256=sha(p2)) for p2 in sorted(files)];payload=sum(x['bytes'] for x in rows)
inv=dict(schema='scoped-new-payload-inventory-v1',written_utc=now,files=rows,payload_bytes_excluding_inventory=payload,inventory_bytes=0,new_payload_bytes=payload,new_file_count=len(rows)+1,excluded='Existing accepted data and ledger/document rewrites; the widened grids, discovery payloads, brief, sampler v9, scripts, receipts and snapshots counted.')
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
pointer=f'**9 November (qualification block) – WIDENED GRIDS QUALIFY; DISCOVERY ROUND 1 RECORDED; THE ASSEMBLY BRIEF IS READY.** The 50 km trio grids (dem-anchors v9: the v8 capacity constant raised by patcher for the approved views, null path intact) agree with the approved 38 km context to 3-4 cm RMS with 99.6 percent texture retention despite the 13.18 m/px export: the support concern is empirically closed at the 25 m target; border-ring statistics captured (adjacency law). Three readback failures (missing rasterio interpreter, the v8 bound, an out-dir collision) retained and charged with the successes. Discovery round 1: iowa’s export rendered EMPTY under nebraska’s locked mosaic rule (round 2 locks iowa’s own raster IDs; coverage true); LINZ, ELVIS, IGN FR and EA UK reachable; Poland WCS and GSI failed, retained. The author-requested TERRAIN_REFERENCE_ASSEMBLY_BRIEF_2026-11-09.md is written: 12 types, proposed district categories, demand tallies (D09 44 instances, D15 15, D01 11 lead), provider families with explicit gaps, and the 7-15 global sampling instructions; category splits per type await the author batch by batch. Charges {used:.2f} s owned; replacement clock {cl["owned_seconds_remaining"]:.2f} s; attempts 7/14, layouts {cl["comparison_layouts_used_cumulative"]}/101.'
for rel in docs:
 path=root/rel;b=path.open('rb').read();term=b'\r\n' if b.split(b'\n',1)[0].endswith(b'\r') else b'\n'
 with path.open('wb') as f:f.write(pointer.encode('utf-8')+term+b);f.flush()
summary=dict(owners=len(j['owners']),seconds_this_close=used,replacement_remaining=cl['owned_seconds_remaining'],new_bytes=inv['new_payload_bytes'],new_files=inv['new_file_count'],free_disk_bytes=free)
plan=root/'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md';before=plan.open('rb').read().count(b'\r\n');assert before==498
entry='''
### 9 November (qualification block) – widened grids qualify; discovery round 1; the assembly brief
The widened trio was rebuilt at retained 25 m over 50 km views and read back against the approved 38 km context: overlap agreement 3-4 cm RMS per source (maxima about a metre at resampling edges) and texture ratios 0.9955-0.9963, so the 13.18 m/px export support empirically preserves the approved detail at the 25 m target; the border rings carry their first adjacency-law statistics (relief ranges 87-195 m). The rebuild needed c1_dem_anchors_v9, generated by patcher: the v8 sampler’s bounded-support constant (3,000,000 cells, about 43 km at 25 m) rose to 13,000,000 for the approved 50 km views; this is an implementation capacity bound, not a scientific gate, every other function is AST-identical, and v8-legal requests behave identically. Three readback failures are retained and charged alongside the successes: the first run used an interpreter without rasterio (this line runs under the GIS pilot venv, as on 5 November), the second hit the v8 capacity bound, and the third collided with the output directory the second had left behind.

Candidate discovery round 1: the iowa_till export returned a syntactically valid but EMPTY tiled TIFF (8,998 bytes); the locked USGS export URLs carry per-neighborhood mosaic rules, so nebraska’s rule renders nothing over iowa even though the iowa catalogue query confirms coverage; round 2 will build iowa’s export with raster IDs locked from its own catalogue. Of the six provider probes, LINZ, ELVIS, IGN France and the England EA responded; the Polish WCS capabilities call and the GSI landing failed and are retained as evidence for their own protocol rounds. Separately, on the author’s request, TERRAIN_REFERENCE_ASSEMBLY_BRIEF_2026-11-09.md now carries the full handoff instruction set: twelve terrain types with proposed district categories, the demand tallies from the 105-instance inventory (quiet veined plains 44, fjord coasts 15, alpine massifs 11 leading), provider families per category with explicit continental gaps, the 7-15 globally distributed sampling law, border-context capture, the roster template and the approval flow; the category split for each type still goes to the author for confirmation before its rosters are built. Five owner receipts; no attempt, no layout; nothing is eligibility or acceptance.
'''
with plan.open('ab') as f:f.write(entry.encode('utf-8')+b'Close checkpoint: '+json.dumps(summary).encode()+b'\n')
after=plan.open('rb').read().count(b'\r\n');assert after==498,(before,after)
print(json.dumps(summary,indent=2))
