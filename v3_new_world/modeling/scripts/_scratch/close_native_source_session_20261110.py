"""Close the bounded native-source check using the established ledger protocol.
REUSE CHECK: close_gsi_source_session_20261110 supplies snapshots, accounting,
atomic publishing, self-sized inventory and byte-preserved document history.
"""
from pathlib import Path
import datetime, hashlib, json, os, shutil
root=Path(__file__).resolve().parents[4]; ev=root/'ChatGPT/world_model/evidence'; cycle=ev/'LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def publish(p,raw):
    tmp=p.with_name(p.name+'.close-tmp')
    with tmp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(tmp,p)
def save(p,obj):
    old=p.read_bytes() if p.exists() else b'';nl='\r\n' if b'\r\n' in old else '\n'
    publish(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+(json.dumps(obj,indent=2,ensure_ascii=False)+'\n').replace('\n',nl).encode())
lp=cycle/'repair25_approved_cycle_20261101.json'; rp=root/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp);ret=read(rp);assert len(j['owners'])==411 and j['status']=='FOREIGN_SOURCE_QUALITY_GAPS_RECORDED'
assert j['candidate_attempts_used']==7 and ret['new_payload_bytes_since_audit']==18064410586
test=read(root/'test-results/native-source-local-20261110.json'); assert test['passed'] and test['tests_run']==284 and not test['skipped']
names=['native_target_locations_20261110','native_target_locations_20261110_r2','pl_native_index_20261110','pl_native_index_20261110_r2','pl_native_files_20261110','pl_native_comparison_20261110','native_independent_check_20261110']
owners=[]
for name in names:
    p=ev/(name+'_owner.result.json');r=read(p)
    assert r['accounting']['active_processes']==0 and all(Path(o['result'])!=p for o in j['owners'])
    owners.append(dict(result=str(p),seconds=r['elapsed_seconds'],state=r['state'],active_processes=0,peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes']))
now=datetime.datetime.now(datetime.timezone.utc);stamp=now.isoformat();out=cycle/'native_source_session_close_20261110';out.mkdir()
docs=['CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md']
for i,p in enumerate([lp,rp]+[root/n for n in docs]):shutil.copy2(p,out/('before_close_%d_'%i+p.name))
used=sum(o['seconds'] for o in owners);j['owners'].extend(owners);j['new_owned_seconds']+=used
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds'];j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp=j['production_focused_plan_20261106'];fp['charged_seconds_this_cycle']+=used;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
al=fp['allowance_replacement_20261108'];cl=al['close_20261109'];assert cl['owned_seconds_remaining']==23567.81 and cl['comparison_layouts_used_cumulative']==93
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+used,2);cl['owned_seconds_remaining']=round(cl['owned_seconds_remaining']-used,2)
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+used,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-used,2)
files=set(out.rglob('*'))
for name in names:
    files.update((cycle/name).rglob('*'));files.update(ev.glob(name+'_owner.*'))
scripts=['locate_native_checks_20261110.py','locate_native_checks_20261110_r2.py','make_locate_native_checks_r2.py','prepare_native_comparison_20261110.py','compare_polish_native_20261110.py','verify_native_comparison_20261110.py','close_native_source_session_20261110.py']
files.update(root/'v3_new_world/modeling/scripts/_scratch'/n for n in scripts)
files.update((root/'test-results').glob('native-source-local-20261110.*'))
files.add(root/'ChatGPT/world_model/LP_E024_NATIVE_SOURCE_CHECK_2026-11-10.md')
prior=set()
for invpath in j['new_payload_inventories']:
    p=Path(invpath)
    if p.is_file():prior.update(str(Path(r['path']).resolve()) for r in read(p).get('files',[]))
files={p for p in files if p.is_file() and str(p.resolve()) not in prior}
rows=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files)]
payload=sum(r['bytes'] for r in rows);ip=out/'RETENTION.json';inv=dict(schema='scoped-new-payload-inventory-v1',written_utc=stamp,files=rows,payload_bytes_excluding_inventory=payload,inventory_bytes=0,new_payload_bytes=payload,new_file_count=len(rows)+1,excluded='Existing document/ledger rewrites, previously charged paths, Git objects, temporary helper files outside the project and unmeasured network buffers. Retained payload, not total creation or sampled I/O.')
for _ in range(12):
    save(ip,inv);size=ip.stat().st_size
    if size==inv['inventory_bytes']:break
    inv['inventory_bytes']=size;inv['new_payload_bytes']=payload+size
assert ip.stat().st_size==inv['inventory_bytes'];charge=inv['new_payload_bytes'];j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip))
cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['status']='POLAND_WCS_ZERO_ARTIFACT_CONFIRMED';j['written_utc']=stamp
j['native_source_check_20261110']=dict(owners=owners,owned_seconds=used,inventory=str(ip),tests=284,skips=0,terrain_attempts=0,layouts=0,
    poland='Native LiDAR 127.93 m at a large-WCS zero; small-WCS same-grid overlap has 1009 nonzero cells where the large delivery has zeros. Saved 25 m WCS grids remain failed qualification evidence.',
    japan='31 exact missing-cell locations retained; native download requires GSI account access and remains pending.',eligible=False,mask_round_held=True)
free=shutil.disk_usage(root).free;assert free>=j['min_free_bytes'] and cl['new_output_bytes_remaining']>=0;save(lp,j)
ret['new_payload_bytes_since_audit']+=charge;ret['current_free_disk_bytes']=free;ret['written_utc']=stamp
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=inv['new_file_count'],written_utc=stamp));save(rp,ret)
next_action='Test the provider-compressed native XYZ format against the retained Polish ASCII sheet before a deduplicated coverage/cost plan. Japan native files await GSI account access. Exclusion masks remain HELD; marine spacing and shore decisions remain open.'
pointer=(f'**10 November - Polish WCS zero artifact confirmed against native LiDAR.** The original sheet gives 127.93 m at a delivered zero; 1009/1024 colocated WCS cells differ between zero and positive terrain. Preserve the 25 m WCS grids as failed qualification evidence. One native sheet acquired; the adjacent transfer timed out. Japan\'s 31 missing cells are located exactly; authenticated native access is pending. Record: ChatGPT/world_model/LP_E024_NATIVE_SOURCE_CHECK_2026-11-10.md. All 284 local tests pass, zero skips. Owners 418; remaining {cl["owned_seconds_remaining"]:.2f} s; attempts 7/14, layouts 93/101; output remaining {cl["new_output_bytes_remaining"]} bytes. Next: {next_action}')
for name in docs:
    p=root/name;old=p.read_bytes();nl=b'\r\n' if old.split(b'\n',1)[0].endswith(b'\r') else b'\n';publish(p,pointer.encode()+nl+nl+old)
start=datetime.datetime(2026,11,11,2,4,50,tzinfo=datetime.timezone.utc)
entry=(f'\n## 10 November 2026: native LiDAR resolves a Polish WCS zero\n\n{pointer}\n\nSeven owners, two failed workers; {used:.6f} s charged, all children closed. The original location diagnostic failed its assumed EPSG:4326 guard; retained GML declares EPSG:2180 northing/easting. Stderr was unavailable for that failure; the independent check reproduces the assertion. The native transfer retained one verified original before `TimeoutError: Cooperative response budget reached`. The fresh-index sequencing anomaly is documented in the source record. No failure overwritten or scientific gate weakened.\nWall-clock spent: {(now-start).total_seconds():.1f} s from the recorded checkpoint {start.isoformat()} through {stamp}; initial reading before that checkpoint and subsequent Git/CI are not included.\nCompute and disk consumed: peak job memory {max(o["peak_memory_bytes"] for o in owners)} bytes; {charge} retained new bytes; {free} free bytes; retention {ret["new_payload_bytes_since_audit"]} bytes since audit. Full suite: 284 tests, zero skips, {test["seconds"]:.6f} s. Manifest v2 valid, 75 identities, production_ready false; tests remain separate from owned terrain time.\nFiles added: {inv["new_file_count"]} inventoried retained files; no file-count cap. Native payload stays local; original GML and before-close snapshots retain exact bytes. No cleanup or install.\nProduct value: independently verified native heights demonstrate that the sampled WCS zero is not real zero-height terrain, preventing defective 25 m sources from entering the bank. Exact Japan native-query locations are ready; source qualification, GSI access, masks and marine decisions remain pending. No terrain pins, authored geography or attempt/layout counters changed.\n')
plan=root/'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md';raw=plan.read_bytes();assert raw.count(b'\r\n')==498;publish(plan,raw+entry.encode());assert plan.read_bytes().count(b'\r\n')==498
p=root/'CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md';raw=p.read_bytes().replace(b'section 16 is current',b'section 17 is current')
raw=raw.replace(b'The GSI/source-quality continuation is on `codex/gsi-source-round-20261110`; check its CI/merge state on GitHub.',b'GSI/source-quality PR #16 is merged. The native-source continuation is on `codex/native-source-check-20261110`; check its CI/merge state on GitHub.')
publish(p,raw+('\n## 17. Native-source checkpoint, 10 November\n\n'+pointer+f'\n\n{used:.6f} s and {charge} retained bytes charged. No source admission or production launch. The large Polish WCS delivery is unfit for use as terrain at the demonstrated locations; never interpret its finite-value pass as source-quality acceptance.\n').encode())
p=root/'ChatGPT/world_model/LP_E024_GLOBAL_SOURCE_ROSTER_2026-11-09.md';publish(p,p.read_bytes()+('\n## 10 November native-source checkpoint\n\n'+pointer+'\n').encode())
print(json.dumps(dict(owners=len(j['owners']),owned_seconds=used,remaining_seconds=cl['owned_seconds_remaining'],new_bytes=charge,output_remaining=cl['new_output_bytes_remaining'],retention_bytes=ret['new_payload_bytes_since_audit'],free_disk_bytes=free,new_file_count=inv['new_file_count']),indent=2))
