"""Close the bounded Southland source round, including every failed attempt.
REUSE CHECK: close_reference_integration_20261109_r2 owner clocks, snapshots,
self-sizing inventory, pointer documents and mixed-newline work-record append.
Existing JSON newline conventions are preserved. No terrain producer runs.
"""
from pathlib import Path
import datetime, hashlib, json, shutil, zipfile

root=Path(__file__).resolve().parents[4]
ev=root/'ChatGPT/world_model/evidence'; cycle=ev/'LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,j):
    old=p.read_bytes() if p.exists() else b''
    nl='\r\n' if b'\r\n' in old else '\n'
    raw=(json.dumps(j,indent=2,ensure_ascii=False)+'\n').replace('\n',nl).encode('utf-8')
    p.write_bytes((b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+raw)

lp=cycle/'repair25_approved_cycle_20261101.json'
rp=root/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp);ret=read(rp)
assert len(j['owners'])==358 and j['status']=='IOWA_GRID_READBACK_RECORDED'
assert j['candidate_attempts_used']==7 and ret['new_payload_bytes_since_audit']==16375624320
test=read(root/'test-results/linz-source-round-20261110-r1.json')
assert test['passed'] and test['tests_run']==266 and not test['skipped']
rb=read(cycle/'linz_grid_readback_20261110_r4/out/READBACK.json')
assert rb['status']=='SOUTHLAND_GRID_READBACK_EVIDENCE_NOT_ELIGIBILITY' and not rb['eligible']
for grid in rb['grids'].values():assert sha(Path(grid['path']))==grid['sha256'] and grid['saved_array_equal']
receipts=sorted(ev.glob('linz*20261110*result.json'));assert len(receipts)==8
owners=[]
for p in receipts:
    r=read(p);assert r['accounting']['active_processes']==0
    assert all(Path(o['result'])!=p for o in j['owners'])
    owners.append(dict(result=str(p),seconds=r['elapsed_seconds'],state=r['state'],active_processes=0,
                       peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes']))
assert sum(o['state']=='WORKER_FAILURE' for o in owners)==4
now=datetime.datetime.now(datetime.timezone.utc);stamp=now.isoformat()
out=cycle/'linz_source_close_20261110';out.mkdir()
docs=['CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md',
      'ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md',
      'ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md']
for i,p in enumerate([lp,rp]+[root/n for n in docs]):shutil.copy2(p,out/('before_close_%d_'%i+p.name))

# Text copies retain original provider bytes for Git review; hashes are checked
# against the acquisition manifests, not reconstructed from this narrative.
metadata=out/'provider_metadata';metadata.mkdir()
for folder,ident in [('linz_metadata_20261110_r2','southland_dem_service'),
        ('linz_metadata_20261110_r2','southland_dem_iteminfo'),
        ('linz_catalogue_20261110','overview_footprints'),('linz_catalogue_20261110','native_ids'),
        ('linz_catalogue_20261110','centre_native')]:
    p=cycle/folder/'out';m=read(p/'manifest.json');assert sha(p/'raw_gis_assets.zip')==m['archive_sha256']
    a=next(x for x in m['assets'] if x['id']==ident)
    with zipfile.ZipFile(p/'raw_gis_assets.zip') as z:raw=z.read(a['member'])
    assert hashlib.sha256(raw).hexdigest()==a['sha256'];json.loads(raw)
    (metadata/(ident+'.json')).write_bytes(raw)

used=sum(o['seconds'] for o in owners);j['owners'].extend(owners)
j['new_owned_seconds']+=used
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds']
j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp=j['production_focused_plan_20261106'];fp['charged_seconds_this_cycle']+=used
fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
assert cl['owned_seconds_remaining']==25367.28 and cl['comparison_layouts_used_cumulative']==93
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+used,2)
cl['owned_seconds_remaining']=round(cl['owned_seconds_remaining']-used,2)
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+used,2)
al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-used,2)

files=set(out.rglob('*'))
for folder in cycle.glob('linz*20261110*'):
    if folder.is_dir():files.update(folder.rglob('*'))
files.update(ev.glob('linz*20261110*'))
files.update((root/'v3_new_world/modeling/scripts/_scratch').glob('*linz*20261110*.py'))
files.update([root/'test-results/linz-source-round-20261110-r1.json',
              root/'ChatGPT/world_model/LP_E024_SOUTHLAND_ACQUISITION_2026-11-10.md'])
prior=set()
for invpath in j['new_payload_inventories']:
    p=Path(invpath)
    if p.is_file():prior.update(str(Path(r['path']).resolve()) for r in read(p).get('files',[]))
files={p for p in files if p.is_file() and str(p.resolve()) not in prior}
rows=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files)]
payload=sum(r['bytes'] for r in rows);ip=out/'RETENTION.json'
inv=dict(schema='scoped-new-payload-inventory-v1',written_utc=stamp,files=rows,
    payload_bytes_excluding_inventory=payload,inventory_bytes=0,new_payload_bytes=payload,new_file_count=len(rows)+1,
    excluded='Existing document/ledger rewrites, previously charged files, Git objects; no terrain output. No deletion.')
for _ in range(12):
    save(ip,inv);size=ip.stat().st_size
    if size==inv['inventory_bytes']:break
    inv['inventory_bytes']=size;inv['new_payload_bytes']=payload+size
assert ip.stat().st_size==inv['inventory_bytes']
charge=inv['new_payload_bytes'];j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip))
cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge
al['new_output_bytes_remaining_at_record']-=charge
j['status']='SOUTHLAND_GRID_READBACK_RECORDED';j['written_utc']=stamp
j['southland_source_round_20261110']=dict(readback=str(cycle/'linz_grid_readback_20261110_r4/out/READBACK.json'),
    owners=owners,owned_seconds=used,inventory=str(ip),eligible=False,mask_round_held=True,
    next_provider='ELVIS NSW rolling slopes',terrain_attempts=0,layouts=0)
free=shutil.disk_usage(root).free;assert free>=j['min_free_bytes'] and cl['new_output_bytes_remaining']>=0
save(lp,j)
ret['new_payload_bytes_since_audit']+=charge;ret['current_free_disk_bytes']=free;ret['written_utc']=stamp
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,
    new_file_count=inv['new_file_count'],written_utc=stamp));save(rp,ret)

pointer=(f'**10 November - Southland source acquired and read back at 25 m.** The fixed LP-E024 NZ candidate now has '
    f'a 50 km view and a 53 km support grid, both reloaded exactly. Original 8 m delivery from locked 3 m LiDAR '
    f'overviews and a native 1 m centre sample are retained. Qualification is pending; exclusion masks remain HELD. '
    f'Record: ChatGPT/world_model/LP_E024_SOUTHLAND_ACQUISITION_2026-11-10.md. Owners 366; remaining '
    f'{cl["owned_seconds_remaining"]:.2f} s; attempts 7/14, layouts 93/101; output remaining '
    f'{cl["new_output_bytes_remaining"]} bytes. Next provider: ELVIS NSW rolling slopes.')
for name in docs:
    p=root/name;old=p.read_bytes();nl=b'\r\n' if old.split(b'\n',1)[0].endswith(b'\r') else b'\n'
    p.write_bytes(pointer.encode()+nl+nl+old)
plan=root/'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md'
old=plan.read_bytes();assert old.count(b'\r\n')==498
elapsed=(now-datetime.datetime(2026,11,10,14,44,tzinfo=datetime.timezone.utc)).total_seconds()
entry=(f'\n## 10 November 2026: Southland source acquisition and readback\n\n{pointer}\n\n'
    'Existing raw-GIS downloader and GDAL source sampler reused. Eight owner attempts, including the output-parent '
    'failure, two strict CRS-check failures and the oversized-member guard failure, are retained and charged. '
    'Final readback verifies explicit projection/datum parameters and coordinate transforms using original WKT, '
    'lossless row-window tiling, finite 53 km support and exact saved float32 arrays. No core producer changed. '
    'Native sample comparison RMS 0.050712 m is local evidence only. Scientific imagery and morphology remain pending. '
    f'All 266 tests pass without skips in {test["seconds"]:.2f} s; manifest valid (75 identities), production_ready false.\n'
    f'Wall-clock spent: {elapsed:.1f} s from 2026-11-10 14:44:00 UTC through this close ({stamp}); Git/CI follow.\n'
    f'Compute and disk consumed: {used:.6f} s owned, {test["seconds"]:.2f} s engineering suite, peak job memory '
    f'1,199,570,944 bytes; {charge} new retained bytes; free disk {free} bytes.\n'
    f'Files added: {inv["new_file_count"]} inventoried files, including metadata, original and derived payloads, '
    'receipts, scripts, test report and before-close snapshots; no file-count cap.\n'
    'Product value: a fifth large LP-E024 reference view is available for qualification, adding Oceania coverage '
    'while retaining source fidelity evidence, failed attempts and all author holds.\n')
plan.write_bytes(old+entry.encode());assert plan.read_bytes().count(b'\r\n')==498
handoff=root/'CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md';raw=handoff.read_bytes()
raw=raw.replace(b'fresh siblings the owner creates (mkdir only their parent)',
                b'fresh siblings created by the worker, not the owner (mkdir only their parent before launch; direct downloaders need an existing parent)')
raw=raw.replace(b'LINZ NZ first (lowest risk), then ELVIS AU, IGN France, England EA.',
                b'LINZ NZ acquisition/readback completed 10 November (qualification pending); next ELVIS AU, then IGN France and England EA.')
raw=raw.replace(b'## 6. Resource and ledger state (at this handoff)',b'## 6. Resource and ledger state (original handoff; section 12 is current)')
handoff.write_bytes(raw+('\n## 12. Southland source checkpoint, 10 November\n\n'+pointer+
    f'\n\n{charge} bytes newly charged; retention {ret["new_payload_bytes_since_audit"]} bytes since audit. '
    f'Eight owners consumed {used:.6f} s, with all children closed. All 266 local tests pass, no skips. '
    'The original service WKT needs explicit semantic/numerical checks; strict EPSG lookup and CRS equality fail. '
    'The existing sampler allows at most 20 million cells per member: lossless local tiling, with decoded equality, '
    'resolved that bound without changing guards. See the source record for exact attempts, sampling chain and limitations. '
    'The earlier four US readbacks and six original reference identities remain preserved. No mask, terrain, layout or eligibility approval is inferred.\n').encode())
roster=root/'ChatGPT/world_model/LP_E024_GLOBAL_SOURCE_ROSTER_2026-11-09.md'
with roster.open('ab') as f:f.write(('\n## 10 November acquisition checkpoint\n\n'+pointer+'\n').encode())
print(json.dumps(dict(owners=len(j['owners']),owned_seconds=used,remaining_seconds=cl['owned_seconds_remaining'],
    new_bytes=charge,output_remaining=cl['new_output_bytes_remaining'],retention_bytes=ret['new_payload_bytes_since_audit'],
    free_disk_bytes=free,new_file_count=inv['new_file_count']),indent=2))
