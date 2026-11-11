"""Close expanded GEDI intake using the previous atomic checkpoint recipe.
REUSE: close_gedi_intake_20261111 snapshots, converged inventory, owner ledger.
"""
from pathlib import Path
import datetime,hashlib,json,os,shutil
R=Path(__file__).resolve().parents[4];E=R/'ChatGPT/world_model/evidence';B=E/'LP_R04_20261025';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def publish(p,raw):
 tmp=p.with_name(p.name+'.gedi-expansion-close-tmp')
 with tmp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
 os.replace(tmp,p)
def save(p,j):
 old=p.read_bytes() if p.exists() else b'';nl='\r\n' if b'\r\n' in old else '\n';publish(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+(json.dumps(j,indent=2,ensure_ascii=False)+'\n').replace('\n',nl).encode())
lp=B/'repair25_approved_cycle_20261101.json';rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json';j=read(lp);ret=read(rp);fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109'];assert len(j['owners'])==611 and cl['owned_seconds_remaining']==579.81 and cl['new_output_bytes_remaining']==855151677
ir=read(B/'gedi_expansion_intake_20261111/out/REPORT.json');proof=read(B/'gedi_expansion_verify_20261111/out/REPORT.json');assert proof['passed'] and proof['screened_shots_bit_exact']==97154 and proof['new_raw_shots_in_original_frame']==0
owners=[]
for start in sorted(E.glob('gedi_expansion*_20261111_owner.start.json')):
 p=start.with_name(start.name.replace('.start.json','.result.json'));r=read(p);assert r['accounting']['active_processes']==0 and r['state']=='WORKER_EXITED'
 owners.append(dict(result=str(p),seconds=r['elapsed_seconds'],state=r['state'],active_processes=0,peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes']))
assert len(owners)==2;used=sum(o['seconds'] for o in owners);remaining=round(579.81-used,2)
O=B/'gedi_expansion_checkpoint_20261111';O.mkdir();stamp=datetime.datetime.now(datetime.timezone.utc).isoformat();first=min(datetime.datetime.fromisoformat(read(Path(o['result']).with_name(Path(o['result']).name.replace('.result.json','.start.json')))['written_utc']) for o in owners);wall=(datetime.datetime.fromisoformat(stamp)-first).total_seconds()
docs=['AGENTS.md','CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md'];handoff=R/'CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md';plan=R/'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md'
for i,p in enumerate([lp,rp,handoff,plan]+[R/d for d in docs]):shutil.copy2(p,O/f'before_{i}_{p.name}')
approval=dict(author_reply='Approve 250 MB increase',increment_bytes=250_000_000,owned_seconds_added=0,layouts_added=0,expanded_gedi_request='I requested a larger data set from new guinea with coast, mountain, and more features. same options',southwest_latlon=[-4.89435,132.70737],northeast_latlon=[-1.30571,138.29269],scope='Expanded GEDI calibration intake; no source-mask moves, admission, fitting, composition or stereo production',recorded_utc=stamp)
save(O/'APPROVAL.json',approval);cl['new_output_bytes_remaining']+=250_000_000;al['new_output_bytes_remaining_at_record']+=250_000_000;j['gedi_expansion_approval_20261111']=approval
pointer=f'**11 November - expanded New Guinea GEDI checkpoint.** Author supplied the broader calibration box (SW -4.89435, 132.70737; NE -1.30571, 138.29269) and approved 250 MB additional storage. All 209 files, 980,075,799 bytes, are verified in place: 9,435,853 unique 2021 shots, including every prior shot. The conservative screen retains 97,154 observations on 69 orbits; 94,673 lie outside the existing geographic comparison frame. Estimated heights extend to 4,235.66 m, but coastal/mountain/vegetation classes and matching fine DEMs are not yet qualified. No new observations occur in the original frame; its 2,011 strict paired shots and 14 holdout shots are unchanged. Both owners are closed; {remaining:.2f} owned seconds remain, one layout (106/107), attempts 7/14. A1 admission stays 6,920.196875 km2. Record and remaining storage: ChatGPT/world_model/GEDI_NEW_GUINEA_EXPANSION_2026-11-11.md. No new source admission, weights, composition, fitting, source-mask moves or stereo production.'
for d in docs:
 p=R/d;publish(p,pointer.encode()+b'\n\n'+p.read_bytes())
publish(handoff,handoff.read_bytes().replace(b'section 27 is current',b'section 28 is current')+('\n## 28. Expanded New Guinea GEDI intake, 11 November\n\n'+pointer+'\n').encode());publish(plan,plan.read_bytes()+('\n## Expanded GEDI checkpoint, 11 November\n\n'+pointer+'\n').encode())
record=R/'ChatGPT/world_model/GEDI_NEW_GUINEA_EXPANSION_2026-11-11.md';publish(record,record.read_bytes()+('\n## Verified close\n\n'+pointer+'\n').encode());base=record.read_bytes()
j['owners'].extend(owners);j['new_owned_seconds']+=used;j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds'];j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged'];fp['charged_seconds_this_cycle']+=used;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining'];cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+used,2);cl['owned_seconds_remaining']=remaining;al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+used,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-used,2)
files=set(O.rglob('*'))
for campaign in B.glob('gedi_expansion*_20261111'):files.update(campaign.rglob('*'))
files.update(E.glob('gedi_expansion*_20261111_owner.*'));S=R/'v3_new_world/modeling/scripts/_scratch';files.update([S/'gedi_intake_20261111_r2.py',S/'verify_gedi_expansion_20261111.py',Path(__file__),record])
new=[dict(path=str(p.resolve()),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files) if p.is_file()]
external=[]
for rec in ir['files']:
 p=Path(ir['source_folder'])/rec['name'];s=p.stat();assert (s.st_size,s.st_mtime_ns)==(rec['bytes'],rec['mtime_ns']);external.append(dict(path=str(p),bytes=rec['bytes'],sha256=rec['sha256'],mtime_ns=rec['mtime_ns'],origin='author-run Earthdata subset download; independently read and hashed'))
external_bytes=sum(x['bytes'] for x in external);assert external_bytes==980075799;new+=external
ip=O/'RETENTION.json';sp=O/'CHECKPOINT.json';se=dict(path=str(sp),bytes=0,sha256='0'*64);payload=sum(x['bytes'] for x in new);inv=dict(written_utc=stamp,kind='gedi-expansion-checkpoint',files=new+[se],new_file_count=len(new)+2,inventory_bytes=0,new_payload_bytes=payload,active_owners_uncharged=[],external_execution_seconds_known=False,external_bytes=external_bytes,raw_physical_copies_added=0)
for _ in range(12):
 charge=payload+inv['inventory_bytes']+se['bytes'];tail=f'\nWall-clock spent: {wall:.2f} seconds from first owner to close; later Git/CI excluded.\nCompute and disk consumed: {used:.6f} owned seconds; {charge:,} new bytes, including {external_bytes:,} author-downloaded bytes. Author download time unknown.\nFiles added: {len(new)+2} inventoried paths; zero raw-file copies, layouts or terrain attempts. Remaining output allowance: {cl["new_output_bytes_remaining"]-charge:,} bytes; retention since audit: {ret["new_payload_bytes_since_audit"]+charge:,.0f} bytes, below 50 GB.\nProduct value: verified calibration observations across a much wider elevation/geographic range, with unchanged original holdout and missing matching source coverage made explicit.\n'
 publish(record,base+tail.encode());entry=next(x for x in new if x['path']==str(record));entry.update(bytes=record.stat().st_size,sha256=sha(record));payload=sum(x['bytes'] for x in new)
 summary=dict(owners_charged=2,owned_seconds=used,remaining_seconds=remaining,new_bytes=charge,external_bytes=external_bytes,project_created_bytes=charge-external_bytes,remaining_bytes=cl['new_output_bytes_remaining']-charge,storage_approval_added_bytes=250_000_000,retention_bytes_since_audit=ret['new_payload_bytes_since_audit']+charge,active_owners_uncharged=[],layouts_remaining=1,newly_admitted_area_km2=0,raw_shots=9435853,screened_shots=97154,original_holdout_shots=14,independent_readback_passed=True,production_tests_rerun=False)
 raw=(json.dumps(summary,indent=2,ensure_ascii=False)+'\n').encode();se.update(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest());inv['new_payload_bytes']=payload+inv['inventory_bytes']+len(raw);save(ip,inv);size=ip.stat().st_size
 if size==inv['inventory_bytes'] and charge==inv['new_payload_bytes']:break
 inv['inventory_bytes']=size
else:raise AssertionError('Inventory did not stabilize')
publish(sp,raw);charge=inv['new_payload_bytes'];assert 0<cl['new_output_bytes_remaining']-charge and charge-external_bytes<35_000_000
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge;j['status']='GEDI_EXPANDED_INTAKE_VERIFIED_MATCHING_DEMS_PENDING';j['written_utc']=stamp;j['gedi_expansion_checkpoint_20261111']=dict(inventory=str(ip),summary=str(sp),approval=str(O/'APPROVAL.json'),owners=owners,qualified_new_sources=0,applied_weights=False);j['qualification_round_20261110']['next']='Expanded GEDI observations verified; qualify matching fine source DEM/land cover for representative strata before calibration. Existing masks and original holdout remain unchanged. See GEDI_NEW_GUINEA_EXPANSION_2026-11-11.md.'
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes'];save(lp,j);ret['new_payload_bytes_since_audit']+=charge;ret['current_free_disk_bytes']=free;ret['written_utc']=stamp;ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=inv['new_file_count'],written_utc=stamp));save(rp,ret);print(json.dumps(summary,indent=2))
