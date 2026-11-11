"""Close the GSI protocol and one-request Polish completion/quality check.
REUSE CHECK: close_continuation_session_20261110 provides guarded accounting,
snapshots, atomic writes, unchanged history and self-sized retained inventory.
"""
from pathlib import Path
import datetime,hashlib,json,os,re,shutil
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence';cycle=ev/'LP_R04_20261025'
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
lp=cycle/'repair25_approved_cycle_20261101.json';rp=root/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp);ret=read(rp);assert len(j['owners'])==401 and j['status']=='EA_COLLAR_GAP_POLAND_PARTIAL_RECORDED'
assert j['candidate_attempts_used']==7 and ret['new_payload_bytes_since_audit']==17850149861
test=read(root/'test-results/gsi-local-20261110-r2.json');assert test['passed'] and test['tests_run']==284 and not test['skipped']
pattern=r'^(jp_|pl_single_missing_|pl_grid_readback_|pl_zero_diagnostic_)'
receipts=sorted(p for p in ev.glob('*20261110*result.json') if re.match(pattern,p.name));assert len(receipts)==10
owners=[]
for p in receipts:
    r=read(p);assert r['accounting']['active_processes']==0 and all(Path(o['result'])!=p for o in j['owners'])
    owners.append(dict(result=str(p),seconds=r['elapsed_seconds'],state=r['state'],active_processes=0,peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes']))
now=datetime.datetime.now(datetime.timezone.utc);stamp=now.isoformat();out=cycle/'gsi_source_session_close_20261110';out.mkdir()
docs=['CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md']
for i,p in enumerate([lp,rp]+[root/n for n in docs]):shutil.copy2(p,out/('before_close_%d_'%i+p.name))
used=sum(o['seconds'] for o in owners);j['owners'].extend(owners);j['new_owned_seconds']+=used
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds'];j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp=j['production_focused_plan_20261106'];fp['charged_seconds_this_cycle']+=used;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
al=fp['allowance_replacement_20261108'];cl=al['close_20261109'];assert cl['owned_seconds_remaining']==23652.24 and cl['comparison_layouts_used_cumulative']==93
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+used,2);cl['owned_seconds_remaining']=round(cl['owned_seconds_remaining']-used,2)
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+used,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-used,2)
files=set(out.rglob('*'))
for p in cycle.iterdir():
    if re.match(pattern,p.name) and '20261110' in p.name:files.update(p.rglob('*')) if p.is_dir() else files.add(p)
files.update(p for p in ev.glob('*20261110*') if re.match(pattern,p.name))
scripts=['prepare_gsi_protocol_20261110.py','readback_gsi_probe_20261110.py','compare_gsi_sources_20261110.py','make_gsi_dem_v2.py','diagnose_poland_zeros_20261110.py','close_gsi_source_session_20261110.py']
files.update(root/'v3_new_world/modeling/scripts/_scratch'/n for n in scripts)
files.update((root/'test-results').glob('gsi*20261110*'))
files.update(root/'ChatGPT/world_model'/n for n in ['gsi_dem_v1.py','gsi_dem_v2.py','tests/test_gsi_dem.py','LP_E024_GSI_PROTOCOL_2026-11-10.md','LP_E024_POLAND_GRID_CHECK_2026-11-10.md'])
start=datetime.datetime(2026,11,11,0,32,5,tzinfo=datetime.timezone.utc)
for cache in [root/'v3_new_world/modeling/scripts/__pycache__',root/'ChatGPT/world_model/__pycache__']:
    if cache.exists():files.update(p for p in cache.rglob('*') if p.is_file() and p.stat().st_mtime>=start.timestamp())
prior=set()
for invpath in j['new_payload_inventories']:
    p=Path(invpath)
    if p.is_file():prior.update(str(Path(r['path']).resolve()) for r in read(p).get('files',[]))
files={p for p in files if p.is_file() and str(p.resolve()) not in prior};rows=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files)]
payload=sum(r['bytes'] for r in rows);ip=out/'RETENTION.json';inv=dict(schema='scoped-new-payload-inventory-v1',written_utc=stamp,files=rows,payload_bytes_excluding_inventory=payload,inventory_bytes=0,new_payload_bytes=payload,new_file_count=len(rows)+1,excluded='Existing document/ledger rewrites, previously charged paths, Git objects and unmeasured temporary/buffer bytes. Retained payload, not total creation or sampled I/O.')
for _ in range(12):
    save(ip,inv);size=ip.stat().st_size
    if size==inv['inventory_bytes']:break
    inv['inventory_bytes']=size;inv['new_payload_bytes']=payload+size
assert ip.stat().st_size==inv['inventory_bytes'];charge=inv['new_payload_bytes'];j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip))
cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['status']='FOREIGN_SOURCE_QUALITY_GAPS_RECORDED';j['written_utc']=stamp
j['gsi_poland_quality_20261110']=dict(owners=owners,owned_seconds=used,inventory=str(ip),tests=284,skips=0,terrain_attempts=0,layouts=0,
    gsi='DEM1A/DEM5A centre union still has 31 missing cells; shared heights differ 3.880618 m RMS; no admission',
    poland='36/36 delivery and saved 25 m view/support verified; 10.027825 percent of view is exact zero with absent source NoData metadata; meaning unqualified',eligible=False,mask_round_held=True)
free=shutil.disk_usage(root).free;assert free>=j['min_free_bytes'] and cl['new_output_bytes_remaining']>=0;save(lp,j)
ret['new_payload_bytes_since_audit']+=charge;ret['current_free_disk_bytes']=free;ret['written_utc']=stamp;ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=inv['new_file_count'],written_utc=stamp));save(rp,ret)
next_action='Compare native source files at the Polish zero regions and Japanese missing cells, retaining datum and land/water semantics. No further bulk transfer establishes quality. Exclusion masks remain HELD; marine spacing and shore decisions remain open.'
pointer=(f'**10 November - GSI gaps and completed Polish grids with a quality blocker.** GSI LiDAR centre layers leave 31 shared missing cells. Poland now has verified 25 m view/support grids after one unchanged missing-tile request, but exact zeros occupy 10.027825 percent of its view and remain unqualified. Records: ChatGPT/world_model/LP_E024_GSI_PROTOCOL_2026-11-10.md and LP_E024_POLAND_GRID_CHECK_2026-11-10.md. All 284 local tests pass, zero skips. Owners 411; remaining {cl["owned_seconds_remaining"]:.2f} s; attempts 7/14, layouts 93/101; output remaining {cl["new_output_bytes_remaining"]} bytes. Next: {next_action}')
for name in docs:
    p=root/name;old=p.read_bytes();nl=b'\r\n' if old.split(b'\n',1)[0].endswith(b'\r') else b'\n';publish(p,pointer.encode()+nl+nl+old)
entry=(f'\n## 10 November 2026: GSI protocol, Polish completion and source-quality checks\n\n{pointer}\n\nTen owners, one failed worker; {used:.6f} s charged, all children closed. Exact new failure: `<urlopen error [SSL: UNSAFE_LEGACY_RENEGOTIATION_DISABLED] unsafe legacy renegotiation disabled (_ssl.c:1032)>`; the installed Schannel client retrieved terms with verification enabled. The prior GSI DNS failure is preserved. The specified Polish diagnostic recovered 35 tiles locally and fetched only the missing tile, with unchanged query and timeout. No prior failure was overwritten.\nWall-clock spent: {(now-start).total_seconds():.1f} s from {start.isoformat()} through {stamp}; Git/CI follow.\nCompute and disk consumed: peak job memory {max(o["peak_memory_bytes"] for o in owners)} bytes; {charge} new retained bytes; {free} free bytes; retention {ret["new_payload_bytes_since_audit"]} bytes since audit. Full final suite: 284 tests, zero skips, {test["seconds"]:.6f} s. Both manifests valid and unready; tests remain separate from owned terrain time.\nFiles added: {inv["new_file_count"]} inventoried retained files; no file-count cap. Public metadata and snapshots preserve original bytes and whitespace; native-client private response/connection metadata remains local.\nProduct value: a tested GSI format decoder, an explicit source-coverage gap, and mechanically complete Polish reference grids with the zero-height quality blocker detected before admission. The initial decoder wrongly accepted 16-bit RGB (`AssertionError: ValueError not raised`); v2 rejects it, preserving the v1 8-bit path exactly. Source lineage, zero/missing-cell meaning, filtering, imagery and datum qualification remain open. No authored geography, terrain pins, masks, attempt/layout counts or scientific holds changed.\n')
plan=root/'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md';raw=plan.read_bytes();assert raw.count(b'\r\n')==498;publish(plan,raw+entry.encode());assert plan.read_bytes().count(b'\r\n')==498
p=root/'CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md';raw=p.read_bytes().replace(b'section 15 is current',b'section 16 is current')
raw=raw.replace(b'The next continuation is on `codex/ea-resume-20261110`; check its CI/merge state on GitHub.',b'England/Poland PR #15 is merged. The GSI/source-quality continuation is on `codex/gsi-source-round-20261110`; check its CI/merge state on GitHub.')
publish(p,raw+('\n## 16. GSI protocol and Polish source-quality checkpoint, 10 November\n\n'+pointer+f'\n\n{used:.6f} s and {charge} retained bytes charged. No source admission or production launch. Use gsi_dem_v2 for future GSI PNG decoding; v1 remains the producer of this round\'s verified 8-bit samples. Mechanical coverage and finite values do not resolve the Polish zero-height regions.\n').encode())
p=root/'ChatGPT/world_model/LP_E024_GLOBAL_SOURCE_ROSTER_2026-11-09.md';publish(p,p.read_bytes()+('\n## 10 November GSI and Polish quality checkpoint\n\n'+pointer+'\n').encode())
print(json.dumps(dict(owners=len(j['owners']),owned_seconds=used,remaining_seconds=cl['owned_seconds_remaining'],new_bytes=charge,output_remaining=cl['new_output_bytes_remaining'],retention_bytes=ret['new_payload_bytes_since_audit'],free_disk_bytes=free,new_file_count=inv['new_file_count']),indent=2))
