"""Close England/Poland acquisition and bounded-downloader repair accounting.
REUSE CHECK: close_provider_session_20261110 supplies owner guards, snapshots,
atomic ledger writes, byte-preserving pointers and a self-sized inventory.
"""
from pathlib import Path
import datetime,hashlib,json,os,re,shutil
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
j=read(lp);ret=read(rp);assert len(j['owners'])==385 and j['status']=='FOREIGN_SOURCE_PROTOCOL_GAPS_RECORDED'
assert j['candidate_attempts_used']==7 and ret['new_payload_bytes_since_audit']==17549791423
test=read(root/'test-results/ea-pacing-local-20261110-r2.json');assert test['passed'] and test['tests_run']==277 and not test['skipped']
final=read(cycle/'ea_pl_continuation_outcome_20261110.json');assert final['owners_expected']>=16
receipts=sorted(p for p in ev.glob('*20261110*result.json') if re.match(r'^(ea_rate_diagnostic|ea_resume_probe|pl_)',p.name));assert len(receipts)==final['owners_expected']
owners=[]
for p in receipts:
    r=read(p);assert r['accounting']['active_processes']==0 and all(Path(o['result'])!=p for o in j['owners'])
    owners.append(dict(result=str(p),seconds=r['elapsed_seconds'],state=r['state'],active_processes=0,peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes']))
now=datetime.datetime.now(datetime.timezone.utc);stamp=now.isoformat();out=cycle/'continuation_session_close_20261110';out.mkdir()
docs=['CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md']
for i,p in enumerate([lp,rp]+[root/n for n in docs]):shutil.copy2(p,out/('before_close_%d_'%i+p.name))
used=sum(o['seconds'] for o in owners);j['owners'].extend(owners);j['new_owned_seconds']+=used
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds'];j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp=j['production_focused_plan_20261106'];fp['charged_seconds_this_cycle']+=used;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
al=fp['allowance_replacement_20261108'];cl=al['close_20261109'];assert cl['owned_seconds_remaining']==25130.52 and cl['comparison_layouts_used_cumulative']==93
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+used,2);cl['owned_seconds_remaining']=round(cl['owned_seconds_remaining']-used,2)
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+used,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-used,2)
files=set(out.rglob('*'))
for folder in cycle.iterdir():
    if folder.is_dir() and (re.match(r'^(ea_rate_diagnostic|ea_resume_probe|pl_).*20261110',folder.name) or folder.name=='ea_pl_metadata_public_20261110'):files.update(folder.rglob('*'))
files.add(cycle/'ea_pl_continuation_outcome_20261110.json')
files.update(p for p in ev.glob('*20261110*') if re.match(r'^(ea_rate_diagnostic|ea_resume_probe|pl_)',p.name))
for name in ['make_etopo_windows_v7.py','make_etopo_windows_v8.py','verify_wcs_delivery_20261110.py','probe_native_https_20261110.py','prepare_source_protocol_20261110.py','readback_source_sample_20261110.py','prepare_fixed_wcs_delivery_20261110.py','readback_fixed_wcs_mosaic_20261110.py','prepare_continuation_records_20261110.py','close_continuation_session_20261110.py']:files.add(root/'v3_new_world/modeling/scripts/_scratch'/name)
for name in ['c1_etopo_windows_v7.py','c1_etopo_windows_v8.py']:files.add(root/'v3_new_world/modeling/scripts'/name)
for pattern in ['ea-pacing*20261110*','raw-pause-slow*20261110*']:files.update((root/'test-results').glob(pattern))
files.update([root/'ChatGPT/world_model/LP_E024_EA_PL_CONTINUATION_2026-11-10.md',root/'ChatGPT/world_model/tests/test_raw_gis_pacing.py'])
start=datetime.datetime(2026,11,10,23,44,18,tzinfo=datetime.timezone.utc)
for cache in [root/'v3_new_world/modeling/scripts/__pycache__',root/'ChatGPT/world_model/__pycache__']:
    if cache.exists():files.update(p for p in cache.rglob('*') if p.is_file() and p.stat().st_mtime>=start.timestamp())
prior=set()
for invpath in j['new_payload_inventories']:
    p=Path(invpath)
    if p.is_file():prior.update(str(Path(r['path']).resolve()) for r in read(p).get('files',[]))
files={p for p in files if p.is_file() and str(p.resolve()) not in prior};rows=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files)]
payload=sum(r['bytes'] for r in rows);ip=out/'RETENTION.json';inv=dict(schema='scoped-new-payload-inventory-v1',written_utc=stamp,files=rows,payload_bytes_excluding_inventory=payload,inventory_bytes=0,new_payload_bytes=payload,new_file_count=len(rows)+1,excluded='Existing document/ledger rewrites, previously charged paths, Git objects and unmeasured temporary/buffer bytes. This is retained payload, not total creation or sampled I/O.')
for _ in range(12):
    save(ip,inv);size=ip.stat().st_size
    if size==inv['inventory_bytes']:break
    inv['inventory_bytes']=size;inv['new_payload_bytes']=payload+size
assert ip.stat().st_size==inv['inventory_bytes'];charge=inv['new_payload_bytes'];j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip))
cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['status']=final['ledger_status'];j['written_utc']=stamp;j['ea_pl_continuation_20261110']=dict(owners=owners,owned_seconds=used,inventory=str(ip),outcome=final,terrain_attempts=0,layouts=0,tests=277,skips=0)
free=shutil.disk_usage(root).free;assert free>=j['min_free_bytes'] and cl['new_output_bytes_remaining']>=0;save(lp,j)
ret['new_payload_bytes_since_audit']+=charge;ret['current_free_disk_bytes']=free;ret['written_utc']=stamp;ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=inv['new_file_count'],written_utc=stamp));save(rp,ret)
pointer=(f'**10 November - England collar gap and Poland continuation.** {final["summary"]} Paced raw-GIS downloader v8 passes 277 tests with zero skips. Record: ChatGPT/world_model/LP_E024_EA_PL_CONTINUATION_2026-11-10.md. Owners {len(j["owners"])}; remaining {cl["owned_seconds_remaining"]:.2f} s; attempts 7/14, layouts 93/101; output remaining {cl["new_output_bytes_remaining"]} bytes. Exclusion masks remain HELD. Next: {final["next_action"]}')
for name in docs:
    p=root/name;old=p.read_bytes();nl=b'\r\n' if old.split(b'\n',1)[0].endswith(b'\r') else b'\n';publish(p,pointer.encode()+nl+nl+old)
entry=(f'\n## 10 November 2026: England collar check, Poland source continuation and paced acquisition\n\n{pointer}\n\n{len(owners)} owners, {sum(o["state"]=="WORKER_FAILURE" for o in owners)} failed workers; {used:.6f} s charged; all children closed. Failed attempts and original payloads retained. Exact source failures include the Python certificate issuer error, `HTTP Error 400: Bad Request`, `RemoteDisconnected: Remote end closed connection without response`, and the explicit England collar coverage refusal. Outcome: {final["summary"]}\nWall-clock spent: {(now-start).total_seconds():.1f} s from {start.isoformat()} through {stamp}; Git/CI follow.\nCompute and disk consumed: peak job memory {max(o["peak_memory_bytes"] for o in owners)} bytes; {charge} newly retained bytes, {free} free bytes; retention {ret["new_payload_bytes_since_audit"]} bytes since audit. Full final suite: 277 tests, zero skips, {test["seconds"]:.6f} s. Tests remain separate from owned terrain time. Both manifests validate; production readiness is false.\nFiles added: {inv["new_file_count"]} inventoried retained files; no file-count cap. Provider metadata and before-close snapshots retain original bytes, including whitespace. Native-client cookies remain local.\nProduct value: recovered source access and explicit coverage/fidelity evidence before bank admission; optional pacing now preserves both HTTP response evidence and the cooperative deadline after delayed wakeup. The v7 delayed-wakeup fixture failed with `AssertionError: 2 != 1`; v8 passes, with the v6 default archive unchanged under controlled HTTP/time. Live and prior v7 source receipts remain valid. Sampler, terrain pins, authored features, attempt/layout counts and scientific holds remain unchanged.\n')
plan=root/'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md';raw=plan.read_bytes();assert raw.count(b'\r\n')==498;publish(plan,raw+entry.encode());assert plan.read_bytes().count(b'\r\n')==498
p=root/'CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md';raw=p.read_bytes().replace(b'section 14 is current',b'section 15 is current')
raw=raw.replace(b'The IGN/EA continuation is on `codex/ign-source-round-20261110`; check its CI/merge state on GitHub.',b'IGN/EA PR #14 is merged. The next continuation is on `codex/ea-resume-20261110`; check its CI/merge state on GitHub.')
publish(p,raw+('\n## 15. England and Poland continuation, 10 November\n\n'+pointer+f'\n\n{used:.6f} s and {charge} retained bytes charged. No source admission or production launch follows from code CI. England has a known gap in the required 53 km collar despite no invalid native centres in the acquired part of its 50 km view. Use raw-GIS v8 for future paced requests; v7 remains preserved as this round\'s actual acquisition producer. {final["next_action"]}\n').encode())
p=root/'ChatGPT/world_model/LP_E024_GLOBAL_SOURCE_ROSTER_2026-11-09.md';publish(p,p.read_bytes()+('\n## 10 November England/Poland continuation\n\n'+pointer+'\n').encode())
print(json.dumps(dict(owners=len(j['owners']),owned_seconds=used,remaining_seconds=cl['owned_seconds_remaining'],new_bytes=charge,output_remaining=cl['new_output_bytes_remaining'],retention_bytes=ret['new_payload_bytes_since_audit'],free_disk_bytes=free,new_file_count=inv['new_file_count']),indent=2))
