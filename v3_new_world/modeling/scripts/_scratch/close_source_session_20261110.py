"""Close source discovery and solver repair using established accounting.
REUSE CHECK: close_linz_source_round_20261110 supplies guarded ledger updates,
before-close snapshots, owner rows, self-sized inventory and newline preservation.
This dated closure adds the pre-owner failure and isolated environment payloads.
"""
from pathlib import Path
import datetime, hashlib, json, shutil
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence';cycle=ev/'LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,j):
    old=p.read_bytes() if p.exists() else b'';nl='\r\n' if b'\r\n' in old else '\n'
    p.write_bytes((b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+(json.dumps(j,indent=2,ensure_ascii=False)+'\n').replace('\n',nl).encode())
lp=cycle/'repair25_approved_cycle_20261101.json';rp=root/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp);ret=read(rp);assert len(j['owners'])==366 and j['status']=='SOUTHLAND_GRID_READBACK_RECORDED'
assert j['candidate_attempts_used']==7 and ret['new_payload_bytes_since_audit']==16732092658
test=read(root/'test-results/elvis-solver-local-20261110-r2.json');assert test['passed'] and test['tests_run']==270 and not test['skipped']
coverage=read(cycle/'elvis_coverage_20261110/out/COVERAGE.json');assert not coverage['eligible'] and coverage['filled_cells']==0
receipts=sorted(list(ev.glob('elvis*20261110*result.json'))+list(ev.glob('solver_environment_20261110*result.json')));assert len(receipts)==9
owners=[]
for p in receipts:
    r=read(p);assert r['accounting']['active_processes']==0 and all(Path(o['result'])!=p for o in j['owners'])
    owners.append(dict(result=str(p),seconds=r['elapsed_seconds'],state=r['state'],active_processes=0,peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes']))
assert sum(o['state']=='WORKER_FAILURE' for o in owners)==3
now=datetime.datetime.now(datetime.timezone.utc);stamp=now.isoformat();out=cycle/'source_session_close_20261110';out.mkdir()
docs=['CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md']
for i,p in enumerate([lp,rp]+[root/n for n in docs]):shutil.copy2(p,out/('before_close_%d_'%i+p.name))
used=sum(o['seconds'] for o in owners);unowned=read(cycle/'elvis_grid_readback_20261110/LAUNCH_DIAGNOSIS.json')['elapsed_seconds'];charged=used+unowned
j['owners'].extend(owners);j['new_owned_seconds']+=used;j['unowned_failed_launch_seconds']+=unowned
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds'];j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp=j['production_focused_plan_20261106'];fp['charged_seconds_this_cycle']+=charged;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
al=fp['allowance_replacement_20261108'];cl=al['close_20261109'];assert cl['owned_seconds_remaining']==25265.94 and cl['comparison_layouts_used_cumulative']==93
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+charged,2);cl['owned_seconds_remaining']=round(cl['owned_seconds_remaining']-charged,2)
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+charged,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-charged,2)
files=set(out.rglob('*'))
for pattern in ['elvis*20261110*','solver_environment_20261110','source_metadata_public_20261110']:
    for folder in cycle.glob(pattern):
        if folder.is_dir():files.update(folder.rglob('*'))
for pattern in ['elvis*20261110*','solver_environment_20261110*']:files.update(ev.glob(pattern))
for name in ['.venv','.venv_install_20261110']:files.update((root/'ChatGPT/world_model'/name).rglob('*'))
for pattern in ['*solver*20261110*','*elvis*20261110*']:files.update((root/'test-results').glob(pattern))
for name in ['source_subset_readback_20261110.py','source_coverage_diagnostic_20261110.py','install_project_environment_20261110.py','prepare_session_records_20261110.py','close_source_session_20261110.py']:files.add(root/'v3_new_world/modeling/scripts/_scratch'/name)
for name in ['LP_E024_NSW_SOURCE_ROUND_2026-11-10.md','SOLVER_ENVIRONMENT_REPAIR_2026-11-10.md','requirements-local.txt','tools/run_contract_tests_v5.py','tests/test_contract_runner_dependencies.py']:files.add(root/'ChatGPT/world_model'/name)
start=datetime.datetime(2026,11,10,18,21,28,tzinfo=datetime.timezone.utc)
for cache in [root/'v3_new_world/modeling/scripts/__pycache__',root/'ChatGPT/world_model/__pycache__']:
    if cache.exists():files.update(p for p in cache.rglob('*') if p.is_file() and p.stat().st_mtime>=start.timestamp())
prior=set()
for invpath in j['new_payload_inventories']:
    p=Path(invpath)
    if p.is_file():prior.update(str(Path(r['path']).resolve()) for r in read(p).get('files',[]))
files={p for p in files if p.is_file() and str(p.resolve()) not in prior};rows=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files)]
payload=sum(r['bytes'] for r in rows);ip=out/'RETENTION.json';inv=dict(schema='scoped-new-payload-inventory-v1',written_utc=stamp,files=rows,payload_bytes_excluding_inventory=payload,inventory_bytes=0,new_payload_bytes=payload,new_file_count=len(rows)+1,excluded='Existing document/ledger rewrites, previously charged paths and Git objects. Pip-deleted transient bytes were not individually measured; this is retained payload, not total creation or sampled I/O.')
for _ in range(12):
    save(ip,inv);size=ip.stat().st_size
    if size==inv['inventory_bytes']:break
    inv['inventory_bytes']=size;inv['new_payload_bytes']=payload+size
assert ip.stat().st_size==inv['inventory_bytes'];charge=inv['new_payload_bytes'];j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip))
cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['status']='NSW_COVERAGE_GAP_SOLVER_REPAIRED';j['written_utc']=stamp
j['source_and_solver_round_20261110']=dict(owners=owners,owned_seconds=used,unowned_failed_launch_seconds=unowned,inventory=str(ip),eligible=False,mask_round_held=True,next_provider='IGN France',terrain_attempts=0,layouts=0,solver_environment='ChatGPT/world_model/.venv',tests=270,skips=0)
free=shutil.disk_usage(root).free;assert free>=j['min_free_bytes'] and cl['new_output_bytes_remaining']>=0;save(lp,j)
ret['new_payload_bytes_since_audit']+=charge;ret['current_free_disk_bytes']=free;ret['written_utc']=stamp;ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=inv['new_file_count'],written_utc=stamp));save(rp,ret)
pointer=(f'**10 November - solver absence now fails; NSW coverage gap recorded.** Project-local numerical environment verified, 270 tests pass without skips with user-site unavailable. Fixed NSW view contains NoData; no 25 m grids or eligibility produced. Records: ChatGPT/world_model/SOLVER_ENVIRONMENT_REPAIR_2026-11-10.md and LP_E024_NSW_SOURCE_ROUND_2026-11-10.md. Owners 375; remaining {cl["owned_seconds_remaining"]:.2f} s; attempts 7/14, layouts 93/101; output remaining {cl["new_output_bytes_remaining"]} bytes. Exclusion masks remain HELD. Next provider: IGN France.')
for name in docs:
    p=root/name;old=p.read_bytes();nl=b'\r\n' if old.split(b'\n',1)[0].endswith(b'\r') else b'\n';p.write_bytes(pointer.encode()+nl+nl+old)
elapsed=(now-start).total_seconds();entry=(f'\n## 10 November 2026: required solver repair and fixed-source coverage result\n\n{pointer}\n\nNine owners, including three failures, consumed {used:.6f} s; the pre-owner sandbox failure adds {unowned:.7f} s. All children closed. The original source, failed readback and diagnostic are preserved. Required-import regressions pass; the final full suite took {test["seconds"]:.6f} s. Both manifests validate with production readiness false.\nWall-clock spent: {elapsed:.1f} s from {start.isoformat()} through {stamp}; Git/CI follow.\nCompute and disk consumed: {charged:.6f} s charged; peak job memory {max(o["peak_memory_bytes"] for o in owners)} bytes; {charge} newly retained bytes, {free} free bytes. Pip temporary deletions were not individually measured. Engineering tests remain separate from owned terrain time.\nFiles added: {inv["new_file_count"]} inventoried files, including the isolated environment, wheels, original source, records, scripts and snapshots; no file-count cap.\nProduct value: solver tests cannot silently disappear from a green suite, and NSW insufficient coverage is explicit before bank admission. Existing accepted geography, source arrays, producer pins, terrain attempts and layout counts remain preserved.\n')
plan=root/'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md';raw=plan.read_bytes();assert raw.count(b'\r\n')==498;plan.write_bytes(raw+entry.encode());assert plan.read_bytes().count(b'\r\n')==498
p=root/'CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md';raw=p.read_bytes().replace(b'section 12 is current',b'section 13 is current')
raw=raw.replace(b'The Southland continuation is on `codex/linz-source-round-20261110` until its own CI and merge.',b'Southland PR #11 is merged. The solver/NSW continuation is on `codex/elvis-source-round-20261110` pending its CI and merge.')
raw=raw.replace(b'next ELVIS AU, then IGN France and England EA.',b'ELVIS AU completed with a fixed-footprint coverage gap; next IGN France and England EA.')
raw=raw.replace(b'main Python313 has numpy/scipy/numba/PIL/clarabel;',b'use `ChatGPT/world_model/.venv/Scripts/python.exe` for numerical/test work (isolated from user-site);')
p.write_bytes(raw+('\n## 13. Solver repair and NSW checkpoint, 10 November\n\n'+pointer+f'\n\n{charge} bytes charged; retention {ret["new_payload_bytes_since_audit"]} bytes since audit. All nine owners closed; {charged:.6f} s charged including the pre-owner failure. NSW remains a gap requiring another suitable source at the fixed footprint, or separate approval to move it. Original data and all failed attempts retained; no source sampler or production kernel changed. Use test entry v5; prior missing-solver green reports are historical failures of test admission, not verification of the solver.\n').encode())
with (root/'ChatGPT/world_model/LP_E024_GLOBAL_SOURCE_ROSTER_2026-11-09.md').open('ab') as f:f.write(('\n## 10 November NSW coverage checkpoint\n\n'+pointer+'\n').encode())
print(json.dumps(dict(owners=len(j['owners']),owned_seconds=used,charged_seconds=charged,remaining_seconds=cl['owned_seconds_remaining'],new_bytes=charge,output_remaining=cl['new_output_bytes_remaining'],retention_bytes=ret['new_payload_bytes_since_audit'],free_disk_bytes=free,new_file_count=inv['new_file_count']),indent=2))
