"""Close the bounded collection, preserving incomplete science and access gaps.
REUSE: checkpoint 1 atomic ledger update and path-deduplicated payload inventory.
No source admission, attempt, layout, or resource allowance is added.
"""
from pathlib import Path
import datetime,hashlib,json,os,shutil
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence';b=ev/'LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def publish(p,raw):
    tmp=p.with_name(p.name+'.district-close-tmp')
    with tmp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(tmp,p)
def save(p,j):
    old=p.read_bytes() if p.exists() else b'';nl='\r\n' if b'\r\n' in old else '\n'
    publish(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+(json.dumps(j,indent=2,ensure_ascii=False)+'\n').replace('\n',nl).encode())
lp=b/'repair25_approved_cycle_20261101.json';rp=root/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json';j=read(lp);ret=read(rp)
assert len(j['owners'])==468 and j['candidate_attempts_used']==7
cl=j['production_focused_plan_20261106']['allowance_replacement_20261108']['close_20261109']
assert cl['owned_seconds_remaining']==18845.14 and cl['comparison_layouts_remaining']==3
snap=read(b/'district_snapshot_r4_20261110/out/SNAPSHOT.json');verify=read(b/'district_final_readback_r2_20261110/out/REPORT.json')
assert verify['passed'] and verify['checked']==sum(v['numeric_windows_or_fragments'] for v in snap['banks'].values())+len(snap['additional_reads'])
test=read(root/'test-results/district-transport-20261110.json');assert test['passed'] and test['tests_run']==290 and not test['skipped']
already={str(Path(o['result']).resolve()) for o in j['owners']};owners=[];active=[]
for start in sorted(ev.glob('district_*_owner.start.json')):
    result=start.with_name(start.name.replace('.start.json','.result.json'))
    if not result.exists():active.append(str(start.relative_to(root)));continue
    if str(result.resolve()) in already:continue
    r=read(result);assert r['accounting']['active_processes']==0
    owners.append(dict(result=str(result),seconds=r['elapsed_seconds'],state=r['state'],active_processes=0,peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes']))
assert not active,active
out=b/'district_collection_checkpoint_02_20261110';out.mkdir();stamp=datetime.datetime.now(datetime.timezone.utc).isoformat()
docs=['AGENTS.md','CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md']
for i,p in enumerate([lp,rp]+[root/d for d in docs]):shutil.copy2(p,out/f'before_{i}_{p.name}')
used=sum(o['seconds'] for o in owners);j['owners'].extend(owners);j['new_owned_seconds']+=used;j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds'];j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp=j['production_focused_plan_20261106'];fp['charged_seconds_this_cycle']+=used;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining'];al=fp['allowance_replacement_20261108']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+used,2);cl['owned_seconds_remaining']=round(cl['owned_seconds_remaining']-used,2)
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+used,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-used,2)
count=sum(v['numeric_windows_or_fragments'] for v in snap['banks'].values())
pointer=f'**10 November - district collection stopped with access and qualification gaps, not all-bank completion.** Numeric windows or fragments are retained for {count} approved rows across 20 new banks, plus the eight confirmed A1 sources: material in 21 of 23 banks. Huge-T and large-T have no numeric samples; medium-T has five. Tiny and incomplete survey fragments do not satisfy the 7-15 qualified-example law. No new source is admitted. A1 remains 6,920.196875 km2, 853.803125 km2 short; USGS supplies 92.72 percent. The expanded Uruguay read is the same source and remains unqualified. All collection jobs are closed; {cl["owned_seconds_remaining"]:.2f} owned seconds remain after this checkpoint. Attempts 7/14; layouts 98/101, three remain. Independent saved-grid verification: {verify["checked"]} passed. Full local suite: 290 tests, zero skips. Exact gaps, access evidence, method limitations and consolidated continuation questions: ChatGPT/world_model/DISTRICT_SAMPLE_COLLECTION_2026-11-10.md. Do not run composition, fitting, footprint moves, stereo production or proposed numerical DSM weights from this record.'
for d in docs:
    p=root/d;publish(p,pointer.encode()+b'\n\n'+p.read_bytes())
handoff=root/'CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md';publish(handoff,handoff.read_bytes().replace(b'section 19 is current',b'section 20 is current')+('\n## 20. District collection stopped at explicit gaps\n\n'+pointer+'\n').encode())
plan=root/'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md';raw=plan.read_bytes();assert raw.count(b'\r\n')==498
publish(plan,raw+('\n## District collection close, 10 November\n\n'+pointer+'\n').encode());assert plan.read_bytes().count(b'\r\n')==498
record=root/'ChatGPT/world_model/DISTRICT_SAMPLE_COLLECTION_2026-11-10.md';publish(record,record.read_bytes()+('\n## Final resource close\n\n'+pointer+'\n').encode())
files=set(out.rglob('*'))
for campaign in b.glob('district_*20261110'):files.update(campaign.rglob('*'))
files.update(ev.glob('district_*_owner.*'))
scratch=root/'v3_new_world/modeling/scripts/_scratch'
for pattern in ['district_*20261110*.py','make_district_*20261110*.py','run_district_*20261110*.ps1','close_district_collection_20261110.py']:files.update(scratch.glob(pattern))
files.add(record)
prior=set()
for inv in j['new_payload_inventories']:
    p=Path(inv)
    if p.exists():prior.update(str(Path(x['path']).resolve()) for x in read(p).get('files',[]))
new=[]
for p in sorted(files):
    if p.is_file() and str(p.resolve()) not in prior:new.append(dict(path=str(p.resolve()),bytes=p.stat().st_size,sha256=sha(p)))
payload=sum(x['bytes'] for x in new);ip=out/'RETENTION.json';summary_path=out/'CHECKPOINT.json'
summary_entry=dict(path=str(summary_path.resolve()),bytes=0,sha256='0'*64)
inv=dict(written_utc=stamp,kind='district-collection-final-checkpoint',files=new+[summary_entry],new_file_count=len(new)+2,inventory_bytes=0,new_payload_bytes=payload,active_owners_uncharged=[])
for _ in range(12):
    charge=payload+inv['inventory_bytes']+summary_entry['bytes']
    summary=dict(owners_charged=len(owners),owned_seconds=used,remaining_seconds=cl['owned_seconds_remaining'],new_bytes=charge,remaining_bytes=cl['new_output_bytes_remaining']-charge,retention_bytes_since_audit=ret['new_payload_bytes_since_audit']+charge,active_owners_uncharged=[],layouts_remaining=3,all_banks_complete=False)
    summary_raw=(json.dumps(summary,indent=2,ensure_ascii=False)+'\n').encode();summary_entry.update(bytes=len(summary_raw),sha256=hashlib.sha256(summary_raw).hexdigest())
    inv['new_payload_bytes']=payload+inv['inventory_bytes']+len(summary_raw);save(ip,inv);size=ip.stat().st_size
    if size==inv['inventory_bytes'] and charge==inv['new_payload_bytes']:break
    inv['inventory_bytes']=size
else:raise AssertionError('Final inventory/summary size did not stabilize')
publish(summary_path,summary_raw)
assert ip.stat().st_size==inv['inventory_bytes'];charge=inv['new_payload_bytes']
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['status']='DISTRICT_COLLECTION_STOPPED_WITH_ACCESS_AND_QUALIFICATION_GAPS';j['written_utc']=stamp
j['district_collection_checkpoint_02_20261110']=dict(owners=owners,owned_seconds=used,inventory=str(ip),tests=290,skips=0,verified_grids=verify['checked'],terrain_attempts=0,layouts=0,active_owners_uncharged=[],qualified_new_sources=0,scope_banks=23,banks_with_any_numeric=21,numeric_new_sources=count,LP_masks_author_confirmed=True,all_banks_complete=False)
j['qualification_round_20261110']['next']='Retain confirmed eight masks. New Uruguay coverage needs qualification and confirm plate; collection gaps and continuation questions are in DISTRICT_SAMPLE_COLLECTION_2026-11-10.md. No composition or fitting.'
free=shutil.disk_usage(root).free;assert free>=j['min_free_bytes'] and cl['new_output_bytes_remaining']>=0 and cl['owned_seconds_remaining']>0;save(lp,j)
ret['new_payload_bytes_since_audit']+=charge;ret['current_free_disk_bytes']=free;ret['written_utc']=stamp;ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=inv['new_file_count'],written_utc=stamp));save(rp,ret)
assert summary['remaining_bytes']==cl['new_output_bytes_remaining'] and summary['retention_bytes_since_audit']==ret['new_payload_bytes_since_audit']
print(json.dumps(summary,indent=2))
