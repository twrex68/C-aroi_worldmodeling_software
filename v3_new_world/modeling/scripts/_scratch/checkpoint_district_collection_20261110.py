"""Charge completed collection jobs only, retaining the live jobs for next close.
REUSE: close_qualification_session_20261110 ledger clocks, preserved snapshots,
atomic publication, and self-sized new-payload inventory. No terrain counters.
"""
from pathlib import Path
import datetime,hashlib,json,os,shutil
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence';b=ev/'LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def publish(p,raw):
    tmp=p.with_name(p.name+'.district-tmp')
    with tmp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(tmp,p)
def save(p,j):
    old=p.read_bytes() if p.exists() else b'';nl='\r\n' if b'\r\n' in old else '\n';publish(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+(json.dumps(j,indent=2,ensure_ascii=False)+'\n').replace('\n',nl).encode())
lp=b/'repair25_approved_cycle_20261101.json';rp=root/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json';j=read(lp);ret=read(rp)
assert len(j['owners'])==423 and j['candidate_attempts_used']==7
cl=j['production_focused_plan_20261106']['allowance_replacement_20261108']['close_20261109'];assert cl['owned_seconds_remaining']==23337.24 and cl['comparison_layouts_remaining']==3
test=read(root/'test-results/district-transport-20261110.json');assert test['passed'] and test['tests_run']==290 and not test['skipped']
out=b/'district_collection_checkpoint_01_20261110';out.mkdir();stamp=datetime.datetime.now(datetime.timezone.utc).isoformat()
docs=['CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md']
for i,p in enumerate([lp,rp]+[root/d for d in docs]):shutil.copy2(p,out/f'before_{i}_{p.name}')
already={str(Path(o['result']).resolve()) for o in j['owners']};owners=[];names=[];active=[]
for start in sorted(list(ev.glob('district_*_owner.start.json'))+list(ev.glob('uruguay_capacity_*_owner.start.json'))):
    result=start.with_name(start.name.replace('.start.json','.result.json'))
    if not result.exists():active.append(str(start.relative_to(root)));continue
    if str(result.resolve()) in already:continue
    r=read(result);assert r['accounting']['active_processes']==0
    owners.append(dict(result=str(result),seconds=r['elapsed_seconds'],state=r['state'],active_processes=0,peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes']));names.append(start.name.removesuffix('_owner.start.json'))
used=sum(o['seconds'] for o in owners);j['owners'].extend(owners);j['new_owned_seconds']+=used;j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds'];j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp=j['production_focused_plan_20261106'];fp['charged_seconds_this_cycle']+=used;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining'];al=fp['allowance_replacement_20261108']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+used,2);cl['owned_seconds_remaining']=round(cl['owned_seconds_remaining']-used,2);al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+used,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-used,2)
record=root/'ChatGPT/world_model/DISTRICT_SAMPLE_COLLECTION_2026-11-10.md'
pointer=f'**10 November - author confirmed the eight LP masks; collection expanded to all 23 confirmed district banks and is IN PROGRESS.** PR #18 is merged. The eight LP source masks admit 6,920.196875 km2, still 853.803125 km2 short of unit-1 under single use; USGS supplies 92.72 percent. The author instructed collection through samples for all requisite defined districts, then a consolidated question list. New windows and fragments are retained at 25 m but are not qualified bank members. Scope, source hashes, coverage gaps and transport validation: ChatGPT/world_model/DISTRICT_SAMPLE_COLLECTION_2026-11-10.md. Other mountain pairing rows and unconfirmed categories remain proposals. No composition, fitting or new numerical DSM weighting. Completed-owner checkpoint charges {used:.6f} s; {len(j["owners"])} owners recorded; {cl["owned_seconds_remaining"]:.2f} s remain before the still-active jobs are charged. Attempts 7/14; layouts 98/101, three remain. Full local suite: 290 tests, zero skips. Continue acquisition and qualification evidence, preserve all gaps, and ask the final consolidated questions at the authorized stopping point.'
for d in docs:
    p=root/d;publish(p,pointer.encode()+b'\n\n'+p.read_bytes())
entry=f'\n## Completed-owner checkpoint 1\n\n{pointer}\n\nThis checkpoint is not the end of collection. Still-active owner start records: '+', '.join(active)+'. Completed job failures and their payloads are charged. Native archive integrity checks passed for Mayotte, Reunion, Guadeloupe and Martinique. Japanese decoding matched 259,002 original GSI cells exactly; two anomalous Hyogo cells interrupted Awaji and remain preserved for exclusion review. Several metadata interruptions were local child-process quota failures; using the existing two-CPU owner setting gave the child chain room and recovered them. Public DEMNAS catalogue and uniform product export requests timed out.\n'
publish(record,record.read_bytes()+entry.encode())
handoff=root/'CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md';publish(handoff,handoff.read_bytes().replace(b'section 18 is current',b'section 19 is current')+('\n## 19. Expanded district collection, in progress\n\n'+pointer+'\n').encode())
plan=root/'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md';raw=plan.read_bytes();assert raw.count(b'\r\n')==498;publish(plan,raw+entry.encode());assert plan.read_bytes().count(b'\r\n')==498
files=set(out.rglob('*'))
for name in names:files.update((b/name).rglob('*'));files.update(ev.glob(name+'_owner.*'))
scratch=root/'v3_new_world/modeling/scripts/_scratch'
for pattern in ['district_*20261110*.py','make_district_*20261110*.py','run_district_*20261110*.ps1','uruguay_capacity*20261110*.py','acquire_uruguay_capacity*20261110*.py','make_etopo_windows_v9.py','make_etopo_windows_v10.py','checkpoint_district_collection_20261110.py','probe_native_https_20261110.py']:files.update(scratch.glob(pattern))
for p in ['v3_new_world/modeling/scripts/c1_etopo_windows_v9.py','v3_new_world/modeling/scripts/c1_etopo_windows_v10.py','ChatGPT/world_model/tests/test_raw_gis_windows_https.py','ChatGPT/world_model/tests/test_raw_gis_pacing.py']:files.add(root/p)
files.update((root/'test-results').glob('district-transport-20261110*'));files.update((b/'qualification_confirmation_20261110').rglob('*'));files.add(record)
prior=set()
for inv in j['new_payload_inventories']:
    p=Path(inv)
    if p.exists():
        old=read(p);prior.update(str(Path(x['path']).resolve()) for x in old.get('files',[]))
new=[]
for p in sorted(files):
    if p.is_file() and str(p.resolve()) not in prior:new.append(dict(path=str(p.resolve()),bytes=p.stat().st_size,sha256=sha(p)))
payload=sum(x['bytes'] for x in new);ip=out/'RETENTION.json';inv=dict(written_utc=stamp,kind='completed-district-owner-checkpoint',files=new,new_file_count=len(new)+1,inventory_bytes=0,new_payload_bytes=payload,active_owners_uncharged=active)
for _ in range(8):
    save(ip,inv);size=ip.stat().st_size
    if size==inv['inventory_bytes']:break
    inv['inventory_bytes']=size;inv['new_payload_bytes']=payload+size
assert ip.stat().st_size==inv['inventory_bytes'];charge=inv['new_payload_bytes'];j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['status']='DISTRICT_SOURCE_COLLECTION_IN_PROGRESS';j['written_utc']=stamp;j['district_collection_checkpoint_01_20261110']=dict(owners=owners,owned_seconds=used,inventory=str(ip),tests=290,skips=0,terrain_attempts=0,layouts=0,active_owners_uncharged=active,qualified_new_sources=0,scope_banks=23,LP_masks_author_confirmed=True)
j['qualification_round_20261110']['author_confirmation']=True;j['qualification_round_20261110']['newly_admitted_area_km2']=6920.196875;j['qualification_round_20261110']['approval_record']=str(b/'qualification_confirmation_20261110/APPROVAL.json')
free=shutil.disk_usage(root).free;assert free>=j['min_free_bytes'] and cl['new_output_bytes_remaining']>=0 and cl['owned_seconds_remaining']>0;save(lp,j)
ret['new_payload_bytes_since_audit']+=charge;ret['current_free_disk_bytes']=free;ret['written_utc']=stamp;ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=inv['new_file_count'],written_utc=stamp));save(rp,ret)
summary=dict(owners_charged=len(owners),owned_seconds=used,remaining_seconds=cl['owned_seconds_remaining'],new_bytes=charge,remaining_bytes=cl['new_output_bytes_remaining'],active_owners_uncharged=active,layouts_remaining=3)
save(out/'CHECKPOINT.json',summary);print(json.dumps(summary,indent=2))
