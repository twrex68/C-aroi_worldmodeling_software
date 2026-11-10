"""Close the bounded IGN and EA source round with preserved prior accounting.
REUSE CHECK: close_source_session_20261110 supplies guarded owner accounting,
snapshots and a self-sized inventory. No terrain or layout budget is consumed.
"""
from pathlib import Path
import datetime, hashlib, json, os, shutil
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence';cycle=ev/'LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def publish(p,data):
    tmp=p.with_name(p.name+'.close-tmp')
    with tmp.open('xb') as f:f.write(data);f.flush();os.fsync(f.fileno())
    os.replace(tmp,p)
def save(p,j):
    old=p.read_bytes() if p.exists() else b'';nl='\r\n' if b'\r\n' in old else '\n'
    publish(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+(json.dumps(j,indent=2,ensure_ascii=False)+'\n').replace('\n',nl).encode())
lp=cycle/'repair25_approved_cycle_20261101.json';rp=root/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp);ret=read(rp);assert len(j['owners'])==375 and j['status']=='NSW_COVERAGE_GAP_SOLVER_REPAIRED'
assert j['candidate_attempts_used']==7 and ret['new_payload_bytes_since_audit']==17485748713
test=read(root/'test-results/foreign-source-round-20261110-r1.json');assert test['passed'] and test['tests_run']==270 and not test['skipped']
rb=read(cycle/'ea_partial_readback_20261110/out/READBACK.json');assert not rb['eligible'] and rb['completed_tiles']==7 and len(rb['missing_members'])==25
receipts=sorted(list(ev.glob('ign*20261110*result.json'))+list(ev.glob('ea_*20261110*result.json')));assert len(receipts)==10
owners=[]
for p in receipts:
    r=read(p);assert r['accounting']['active_processes']==0 and all(Path(o['result'])!=p for o in j['owners'])
    owners.append(dict(result=str(p),seconds=r['elapsed_seconds'],state=r['state'],active_processes=0,peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes']))
assert sum(o['state']=='WORKER_FAILURE' for o in owners)==3
now=datetime.datetime.now(datetime.timezone.utc);stamp=now.isoformat();out=cycle/'provider_session_close_20261110';out.mkdir()
docs=['CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md']
for i,p in enumerate([lp,rp]+[root/n for n in docs]):shutil.copy2(p,out/('before_close_%d_'%i+p.name))
used=sum(o['seconds'] for o in owners);j['owners'].extend(owners);j['new_owned_seconds']+=used
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds'];j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp=j['production_focused_plan_20261106'];fp['charged_seconds_this_cycle']+=used;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
al=fp['allowance_replacement_20261108'];cl=al['close_20261109'];assert cl['owned_seconds_remaining']==25205.72 and cl['comparison_layouts_used_cumulative']==93
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+used,2);cl['owned_seconds_remaining']=round(cl['owned_seconds_remaining']-used,2)
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+used,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-used,2)
files=set(out.rglob('*'))
for pattern in ['ign*20261110*','ea_*20261110*','provider_metadata_public_20261110']:
    for folder in cycle.glob(pattern):
        if folder.is_dir():files.update(folder.rglob('*'))
for pattern in ['ign*20261110*','ea_*20261110*']:files.update(ev.glob(pattern))
for name in ['probe_http_response_20261110.py','prepare_wcs_metadata_20261110.py','prepare_wcs_probe_20261110.py','prepare_wcs_acquisition_20261110.py','prepare_wcs_acquisition_retry_20261110.py','verify_partial_source_20261110.py','prepare_provider_records_20261110.py','close_provider_session_20261110.py']:files.add(root/'v3_new_world/modeling/scripts/_scratch'/name)
files.update([root/'test-results/foreign-source-round-20261110-r1.json',root/'ChatGPT/world_model/LP_E024_IGN_EA_SOURCE_ROUND_2026-11-10.md'])
start=datetime.datetime(2026,11,10,20,34,19,tzinfo=datetime.timezone.utc)
for cache in [root/'v3_new_world/modeling/scripts/__pycache__',root/'ChatGPT/world_model/__pycache__']:
    if cache.exists():files.update(p for p in cache.rglob('*') if p.is_file() and p.stat().st_mtime>=start.timestamp())
prior=set()
for invpath in j['new_payload_inventories']:
    p=Path(invpath)
    if p.is_file():prior.update(str(Path(r['path']).resolve()) for r in read(p).get('files',[]))
files={p for p in files if p.is_file() and str(p.resolve()) not in prior};rows=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files)]
payload=sum(r['bytes'] for r in rows);ip=out/'RETENTION.json';inv=dict(schema='scoped-new-payload-inventory-v1',written_utc=stamp,files=rows,payload_bytes_excluding_inventory=payload,inventory_bytes=0,new_payload_bytes=payload,new_file_count=len(rows)+1,excluded='Existing document/ledger rewrites, previously charged paths and Git objects. Unexecuted discarded draft and atomic-write temporaries are not measured; this is retained payload, not total creation or sampled I/O.')
for _ in range(12):
    save(ip,inv);size=ip.stat().st_size
    if size==inv['inventory_bytes']:break
    inv['inventory_bytes']=size;inv['new_payload_bytes']=payload+size
assert ip.stat().st_size==inv['inventory_bytes'];charge=inv['new_payload_bytes'];j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip))
cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['status']='FOREIGN_SOURCE_PROTOCOL_GAPS_RECORDED';j['written_utc']=stamp
j['ign_ea_source_round_20261110']=dict(owners=owners,owned_seconds=used,inventory=str(ip),eligible=False,mask_round_held=True,devon_tiles_complete=7,devon_tiles_requested=32,ign_http_status=403,ea_retry_http_status=429,terrain_attempts=0,layouts=0,tests=270,skips=0)
free=shutil.disk_usage(root).free;assert free>=j['min_free_bytes'] and cl['new_output_bytes_remaining']>=0;save(lp,j)
ret['new_payload_bytes_since_audit']+=charge;ret['current_free_disk_bytes']=free;ret['written_utc']=stamp;ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=inv['new_file_count'],written_utc=stamp));save(rp,ret)
pointer=(f'**10 November - France access gap and partial Devon acquisition recorded.** IGN catalogue returned 403; EA retry retained 7/32 verified 8 m tiles before HTTP 429. Native sample comparison passed; no 25 m grids or eligibility. Record: ChatGPT/world_model/LP_E024_IGN_EA_SOURCE_ROUND_2026-11-10.md. Owners 385; remaining {cl["owned_seconds_remaining"]:.2f} s; attempts 7/14, layouts 93/101; output remaining {cl["new_output_bytes_remaining"]} bytes. Exclusion masks remain HELD. Next: resolve EA retry policy before a bounded resume; Poland/Japan protocol rounds remain independent options.')
for name in docs:
    p=root/name;old=p.read_bytes();nl=b'\r\n' if old.split(b'\n',1)[0].endswith(b'\r') else b'\n';publish(p,pointer.encode()+nl+nl+old)
elapsed=(now-start).total_seconds();entry=(f'\n## 10 November 2026: IGN access diagnosis and partial EA source round\n\n{pointer}\n\nTen owners, including three failed workers, consumed {used:.6f} s; all children closed. Exact failures: `HTTP Error 403: Forbidden`, `TimeoutError: The read operation timed out`, `HTTP Error 429: Too Many Requests`. Two failed acquisition attempts stop the EA route for this round. The retained partial archive passes member hashes and raster readback, but 25 tiles are missing. Local CRS accuracy is 2 m; WCS unit metadata conflicts with provider metre units. Both need qualification.\nWall-clock spent: {elapsed:.1f} s from {start.isoformat()} through {stamp}; Git/CI follow.\nCompute and disk consumed: {used:.6f} s charged; peak job memory {max(o["peak_memory_bytes"] for o in owners)} bytes; {charge} newly retained bytes, {free} free bytes. Retention total {ret["new_payload_bytes_since_audit"]} bytes. Full suite: 270 tests, zero skips, {test["seconds"]:.6f} s. Both manifests valid, production readiness false. Tests remain separate from owned terrain time.\nFiles added: {inv["new_file_count"]} inventoried retained files; no file-count cap. Original payloads remain local; copied public metadata is byte-identical. Existing EOF whitespace in before-close snapshots is intentional. No sampled I/O is substituted for retained bytes.\nProduct value: fixed-source protocol, geometry and delivery now have measured evidence and explicit gaps before admission. A future rate-aware EA resume must recover the seven verified members, complete the same footprint and pass full readback before sampling at 25 m. No source sampler, terrain kernel, accepted array, authored feature or scientific gate changed.\n')
plan=root/'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md';raw=plan.read_bytes();assert raw.count(b'\r\n')==498;publish(plan,raw+entry.encode());assert plan.read_bytes().count(b'\r\n')==498
p=root/'CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md';raw=p.read_bytes().replace(b'section 13 is current',b'section 14 is current')
raw=raw.replace(b'The solver/NSW continuation is on `codex/elvis-source-round-20261110` pending its CI and merge.',b'Solver/NSW PR #13 is merged. The IGN/EA continuation is on `codex/ign-source-round-20261110`; check its CI/merge state on GitHub.')
raw=raw.replace(b'next IGN France and England EA.',b'IGN France returned 403; England EA is partial (7/32 tiles) after HTTP 429. See section 14 before further requests.')
publish(p,raw+('\n## 14. France and England checkpoint, 10 November\n\n'+pointer+f'\n\n{charge} bytes charged; retention {ret["new_payload_bytes_since_audit"]} bytes since audit. All ten owners closed; {used:.6f} s charged. Do not issue a third acquisition variation from the failed retry. The source record gives the smallest discriminating tests, exact partial-archive identity and the existing recovery flags. No 25 m Devon grids, masks or terrain were produced. The full bank still needs scientific qualification, followed by the held exclusion review. Marine spacing and shore decisions remain outstanding.\n').encode())
p=root/'ChatGPT/world_model/LP_E024_GLOBAL_SOURCE_ROSTER_2026-11-09.md';publish(p,p.read_bytes()+('\n## 10 November France/England checkpoint\n\n'+pointer+'\n').encode())
print(json.dumps(dict(owners=len(j['owners']),owned_seconds=used,remaining_seconds=cl['owned_seconds_remaining'],new_bytes=charge,output_remaining=cl['new_output_bytes_remaining'],retention_bytes=ret['new_payload_bytes_since_audit'],free_disk_bytes=free,new_file_count=inv['new_file_count']),indent=2))
