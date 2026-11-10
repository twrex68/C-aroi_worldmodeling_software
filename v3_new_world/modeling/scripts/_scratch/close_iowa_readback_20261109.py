"""Close iowa round 3 and the grid readback.
REUSE CHECK: this session's close conventions. Four owner receipts: the
readback coverage failure (round 2's 40 km cannot carry the 50 km view plus
collar), the round-3 502 failure, the round-3 success (54 km trio footprint)
and the readback success. Preserve all owners, counters and prior fields;
no cap or attempt amendment. Work-record append binary LF; CRLF 498.
"""
from pathlib import Path
import json,hashlib,datetime,shutil
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';evd=root/'ChatGPT/world_model/evidence'
out=ev/'iowa_readback_close_20261109';out.mkdir();ip=out/'RETENTION.json'
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,j):Path(p).write_text(json.dumps(j,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
lp=ev/'repair25_approved_cycle_20261101.json';rp=root/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp);ret=read(rp)
assert j['candidate_attempts_used']==7 and len(j['owners'])==353 and j['status']=='IOWA_ROUND2_ACQUIRED_NOT_QUALIFIED'
docs=['CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md']
files=set()
for i,path in enumerate([lp,rp]+[root/p for p in docs]):
 q=out/('before_close_%d_'%i+Path(path).name);shutil.copy2(path,q);files.add(q)
stems=['iowa_grid_readback_20261109_owner','iowa_round3_acquisition_20261109_owner','iowa_round3_acquisition_20261109_owner_r2','iowa_grid_readback_20261109_owner_r2']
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
files.add(root/'v3_new_world/modeling/scripts/_scratch/iowa_round3_acquisition_20261109.py')
files.add(root/'v3_new_world/modeling/scripts/_scratch/iowa_grid_readback_20261109.py')
files.add(root/'v3_new_world/modeling/scripts/_scratch/close_iowa_readback_20261109.py')
prior=set()
for path in j['new_payload_inventories']:
 if Path(path).is_file():prior.update(str(Path(x['path']).resolve()) for x in read(path).get('files',[]))
files={p2 for p2 in files if str(p2.resolve()) not in prior}
rb=read(ev/'iowa_grid_readback_20261109/READBACK.json')
r3=read(ev/'iowa_round3_acquisition_20261109/READBACK.json')
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
status='IOWA_GRID_READBACK_RECORDED'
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
rj['iowa_round3_and_readback_20261109']=dict(
 acquisition=str(ev/'iowa_round3_acquisition_20261109/READBACK.json'),
 readback=str(ev/'iowa_grid_readback_20261109/READBACK.json'),
 why_round3='round 2’s 40 km payload cannot carry the 50 km qualification view plus the 1.5 km collar (COMPARISON HOLD at the sampler); round 3 re-fetched at the 54 km trio footprint, same four locked seamless tiles; one transient 502 from the USGS service retained',
 grid=dict(stats=rb['stats'],trio_context=rb['trio_context'],saved_grid_sha256=rb['saved_grid_sha256'],effective_export_m_per_px=rb['effective_export_m_per_px']),
 verdict='the iowa_till 50 km grid is clean at retained 25 m: 138 m relief range, texture slope RMS 0.0767 (the most dissected of the four areas, in family with the trio at 0.043-0.056); the 13.18 m/px support was validated by the trio overlap readback; exclusion cuts, imagery screening and the author confirm plate remain the next qualification step')
j['written_utc']=now
q=out/'ROUND.json';save(q,dict(status=status,owner_rows=owners,all_owners=len(j['owners']),seconds_this_close=used,remaining_seconds=j['new_execution_seconds_remaining'],replacement_remaining_seconds=cl['owned_seconds_remaining'],layouts_used=cl['comparison_layouts_used_cumulative'],terrain_attempts_used=7));files.add(q)
rows=[dict(path=str(p2),bytes=p2.stat().st_size,sha256=sha(p2)) for p2 in sorted(files)];payload=sum(x['bytes'] for x in rows)
inv=dict(schema='scoped-new-payload-inventory-v1',written_utc=now,files=rows,payload_bytes_excluding_inventory=payload,inventory_bytes=0,new_payload_bytes=payload,new_file_count=len(rows)+1,excluded='Existing accepted data and ledger/document rewrites; the round-3 payloads, the readback grid, receipts, scripts and snapshots counted; the failed runs’ removed partials are not on disk.')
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
pointer=f'**9 November (iowa readback) – THE IOWA GRID IS CLEAN; THE CATEGORY TRIO PLUS IOWA ALL READ BACK AT 25 m.** Round 2’s 40 km payload could not carry the 50 km view plus collar (COMPARISON HOLD), so round 3 re-fetched the 54 km trio footprint (same four locked seamless tiles; one transient USGS 502 retained). The iowa_till grid reads back clean: 138 m relief range, texture slope RMS 0.0767, the most dissected of the four areas and in family with the trio (0.043-0.056). Exclusion cuts, imagery screening and the author confirm plate remain the next qualification step. Charges {used:.2f} s owned; replacement clock {cl["owned_seconds_remaining"]:.2f} s; attempts 7/14, layouts {cl["comparison_layouts_used_cumulative"]}/101.'
for rel in docs:
 path=root/rel;b=path.open('rb').read();term=b'\r\n' if b.split(b'\n',1)[0].endswith(b'\r') else b'\n'
 with path.open('wb') as f:f.write(pointer.encode('utf-8')+term+b);f.flush()
summary=dict(owners=len(j['owners']),seconds_this_close=used,replacement_remaining=cl['owned_seconds_remaining'],new_bytes=inv['new_payload_bytes'],new_files=inv['new_file_count'],free_disk_bytes=free)
plan=root/'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md';before=plan.open('rb').read().count(b'\r\n');assert before==498
entry='''
### 9 November (iowa readback) – the iowa grid is clean at retained 25 m
Round 2’s 40 km payload could not carry the 50 km qualification view plus its 1.5 km collar: the sampler’s COMPARISON HOLD refused the uncovered footprint, which is the guard working as designed. Round 3 re-fetched iowa at the 54 km trio-standard footprint (the same four locked seamless tiles, NAVD 88; one transient 502 from the USGS service retained and charged), and the grid readback under the GIS pilot venv is clean: 2000 by 2000 cells at retained 25 m, all finite, relief range 138.2 m (p5 319.2, p50 364.6, p95 397.5 m above NAVD 88), texture slope RMS 0.0767 against the trio’s 0.0433-0.0558 at the same measure, so iowa is the most dissected of the four category areas, as a till-plain member should be. The 13.18 m/px export support was already validated by the trio overlap readback (99.6 percent texture retention). Four owner receipts (two failures, two successes); exclusion cuts, imagery screening and the author confirm plate remain the next qualification step; no attempt, no layout, no physical step; nothing is eligibility or acceptance.
'''
with plan.open('ab') as f:f.write(entry.encode('utf-8')+b'Close checkpoint: '+json.dumps(summary).encode()+b'\n')
after=plan.open('rb').read().count(b'\r\n');assert after==498,(before,after)
print(json.dumps(summary,indent=2))
