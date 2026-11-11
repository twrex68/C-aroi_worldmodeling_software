"""Close GEDI intake using the prior checkpoint's atomic accounting recipe.
REUSE: close_priority_qualification_20261111 snapshots, owner reconciliation,
path inventories, converged record footer and authoritative allowance section.
"""
from pathlib import Path
import datetime,hashlib,json,os,shutil
R=Path(__file__).resolve().parents[4];E=R/'ChatGPT/world_model/evidence';B=E/'LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def publish(p,raw):
 tmp=p.with_name(p.name+'.gedi-close-tmp')
 with tmp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
 os.replace(tmp,p)
def save(p,j):publish(p,(json.dumps(j,indent=2,ensure_ascii=False)+'\n').encode())
lp=B/'repair25_approved_cycle_20261101.json';rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json';j=read(lp);ret=read(rp)
assert len(j['owners'])==604 and j['candidate_attempts_used']==7
fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109'];assert cl['owned_seconds_remaining']==596.59 and cl['new_output_bytes_remaining']==903691683
for phase in ['hdf','raster']:assert read(B/f'gedi_verify_{phase}_20261111/out/REPORT.json')['passed']
owners=[]
for start in sorted(E.glob('gedi*_20261111_owner.start.json')):
 p=start.with_name(start.name.replace('.start.json','.result.json'));r=read(p);assert r['accounting']['active_processes']==0
 owners.append(dict(result=str(p),seconds=r['elapsed_seconds'],state=r['state'],active_processes=0,peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes']))
assert len(owners)==7;used=sum(o['seconds'] for o in owners);unowned=1.4676097+1.1329533;charged=used+unowned;remaining=round(596.59-charged,2)
O=B/'gedi_checkpoint_20261111';O.mkdir();stamp=datetime.datetime.now(datetime.timezone.utc).isoformat();first=min(datetime.datetime.fromisoformat(read(Path(o['result']).with_name(Path(o['result']).name.replace('.result.json','.start.json')))['written_utc']) for o in owners);wall=(datetime.datetime.fromisoformat(stamp)-first).total_seconds()
docs=['AGENTS.md','CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md'];handoff=R/'CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md';plan=R/'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md'
for i,p in enumerate([lp,rp,handoff,plan]+[R/d for d in docs]):shutil.copy2(p,O/f'before_{i}_{p.name}')
approval=dict(author_reply='Approve 10 GB increase',question='Approve a one-time 10 GB output allowance increase to cover completed Earthdata files and leave roughly 1 GB for further bounded calibration?',increment_bytes=10_000_000_000,owned_seconds_added=0,layouts_added=0,scope='Storage reconciliation and bounded calibration; no admission, terrain fitting, composition, footprint moves or stereo production',recorded_utc=stamp)
save(O/'APPROVAL.json',approval);cl['new_output_bytes_remaining']+=approval['increment_bytes'];al['new_output_bytes_remaining_at_record']+=approval['increment_bytes'];j['gedi_storage_approval_20261111']=approval
pointer=f'**11 November - GEDI intake and diagnostic checkpoint.** The customized Papua download contains 192,769 unique 2021 shots from 31 orbits; all required ground/geoid/quality fields are present. The optional selected-mode field is missing for one coverage beam and explicitly marked. Strict forest screening retains 2,011 shots from six orbits, with DEMNAS minus GEDI median +15.7873 m. The preassigned holdout has only 14 shots; calibration and numerical weights remain unvalidated. Independent raw and raster checks passed. Author approved a one-time 10 GB output allowance increase to reconcile the completed Earthdata downloads. All seven new owners are closed; {remaining:.2f} owned seconds remain; one layout remains (106/107), attempts 7/14. A1 admission stays 6,920.196875 km2. Record and exact remaining storage: ChatGPT/world_model/GEDI_CALIBRATION_INTAKE_2026-11-11.md. No new admission, applied weights, composition, fitting, footprint moves or stereo production.'
for d in docs:
 p=R/d;publish(p,pointer.encode()+b'\n\n'+p.read_bytes())
publish(handoff,handoff.read_bytes().replace(b'section 26 is current',b'section 27 is current')+('\n## 27. GEDI intake and diagnostic, 11 November\n\n'+pointer+'\n').encode());publish(plan,plan.read_bytes()+('\n## GEDI intake checkpoint, 11 November\n\n'+pointer+'\n').encode())
record=R/'ChatGPT/world_model/GEDI_CALIBRATION_INTAKE_2026-11-11.md';publish(record,record.read_bytes()+('\n## Author storage decision and verified close\n\nAuthor reply: **"Approve 10 GB increase"**. Added 10,000,000,000 bytes only; no additional compute, layouts or terrain scope. All source download files, the Earthdata installer and physical retained subset copies are counted. The original full granules remain unverified; their bytes and timestamps are inventoried without claiming content checksums. Author-run download time remains unknown.\n\n'+pointer+'\n').encode());base=record.read_bytes()
j['owners'].extend(owners);j['new_owned_seconds']+=used;j['unowned_failed_launch_seconds']+=unowned;j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds'];j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged'];fp['charged_seconds_this_cycle']+=charged;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining'];cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+charged,2);cl['owned_seconds_remaining']=remaining;al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+charged,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-charged,2)
files=set(O.rglob('*'))
for campaign in B.glob('gedi*_20261111'):files.update(campaign.rglob('*'))
files.update(E.glob('gedi*_20261111_owner.*'));files.update((R/'v3_new_world/modeling/scripts/_scratch').glob('*gedi*20261111.py'));files.add(record)
new=[dict(path=str(p.resolve()),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files) if p.is_file()]
ir=read(B/'gedi_intake_r4_20261111/out/REPORT.json');hashes={x['name']:x['sha256'] for x in ir['files']};external=[]
downloads=Path('C:/Users/Zakalwe/Downloads')
for folder in ['GEDI02_A_003-20261111_230154','GEDI02_A_003-20261111_232949']:
 for p in sorted((downloads/folder).iterdir()):
  assert p.is_file();s=p.stat();external.append(dict(path=str(p),bytes=s.st_size,sha256=hashes.get(p.name),mtime_ns=s.st_mtime_ns,origin='author-run Earthdata download',content_verified=p.name in hashes))
p=downloads/'Earthdata-Download-x64.exe';external.append(dict(path=str(p),bytes=p.stat().st_size,sha256=None,mtime_ns=p.stat().st_mtime_ns,origin='author-downloaded installer, not installed by this round',content_verified=False))
assert len(external)==40;external_bytes=sum(x['bytes'] for x in external);new+=external
ip=O/'RETENTION.json';sp=O/'CHECKPOINT.json';se=dict(path=str(sp),bytes=0,sha256='0'*64);payload=sum(x['bytes'] for x in new)
inv=dict(written_utc=stamp,kind='gedi-intake-checkpoint',files=new+[se],new_file_count=len(new)+2,inventory_bytes=0,new_payload_bytes=payload,active_owners_uncharged=[],external_execution_seconds_known=False,external_bytes=external_bytes,external_note='Original full granules and installer: stat inventory only, not verified content. Subset originals and separate physical copies both count. No deletion or allowance refund.')
for _ in range(12):
 charge=payload+inv['inventory_bytes']+se['bytes'];tail=f'\nWall-clock spent: {wall:.2f} seconds from first owner to close; later Git/CI excluded.\nCompute and disk consumed: {used:.6f} owned seconds plus {unowned:.7f} conservatively charged import-diagnostic seconds; {charge:,} new bytes including {external_bytes:,} author-created download/installer bytes. Author download time unknown.\nFiles added: {len(new)+2} inventoried paths; zero layouts and zero terrain attempts. Remaining output allowance: {cl["new_output_bytes_remaining"]-charge:,} bytes; retention since last audit: {ret["new_payload_bytes_since_audit"]+charge:,.0f} bytes, below 50 GB.\nProduct value: verified independent forest-ground observations and measured DEMNAS differences, with validation insufficiency exposed before any confidence weights are fitted.\n'
 publish(record,base+tail.encode());entry=next(x for x in new if x['path']==str(record));entry.update(bytes=record.stat().st_size,sha256=sha(record));payload=sum(x['bytes'] for x in new)
 summary=dict(owners_charged=7,owned_seconds=used,unowned_import_diagnostic_seconds=unowned,remaining_seconds=remaining,new_bytes=charge,external_bytes=external_bytes,project_created_bytes=charge-external_bytes,remaining_bytes=cl['new_output_bytes_remaining']-charge,storage_approval_added_bytes=10_000_000_000,retention_bytes_since_audit=ret['new_payload_bytes_since_audit']+charge,active_owners_uncharged=[],layouts_remaining=1,newly_admitted_area_km2=0,shots=192769,strict_shots=2011,holdout_shots=14,independent_checks_passed=2,production_tests_rerun=False)
 raw=(json.dumps(summary,indent=2,ensure_ascii=False)+'\n').encode();se.update(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest());inv['new_payload_bytes']=payload+inv['inventory_bytes']+len(raw);save(ip,inv);size=ip.stat().st_size
 if size==inv['inventory_bytes'] and charge==inv['new_payload_bytes']:break
 inv['inventory_bytes']=size
else:raise AssertionError('Inventory did not stabilize')
publish(sp,raw);charge=inv['new_payload_bytes'];assert 0<cl['new_output_bytes_remaining']-charge and charge-external_bytes<150_000_000
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge;j['status']='GEDI_INTAKE_VERIFIED_CALIBRATION_INCOMPLETE';j['written_utc']=stamp;j['gedi_checkpoint_20261111']=dict(inventory=str(ip),summary=str(sp),approval=str(O/'APPROVAL.json'),owners=owners,qualified_new_sources=0,applied_weights=False)
j['qualification_round_20261110']['next']='GEDI intake verified, but holdout sparse and datum/outlier/support issues unresolved. Preserve masks; no weights or admission. See GEDI_CALIBRATION_INTAKE_2026-11-11.md.'
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes'];save(lp,j);ret['new_payload_bytes_since_audit']+=charge;ret['current_free_disk_bytes']=free;ret['written_utc']=stamp;ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=inv['new_file_count'],written_utc=stamp));save(rp,ret);print(json.dumps(summary,indent=2))
