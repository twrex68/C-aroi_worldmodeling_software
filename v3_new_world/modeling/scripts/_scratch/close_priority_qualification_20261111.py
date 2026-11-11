"""Close the approved qualification round with the existing ledger protocol.
REUSE: close_priority_review_20261111 atomic writes, immutable snapshots,
owner reconciliation and path-deduplicated converged payload inventory.
"""
from pathlib import Path
import datetime,hashlib,json,os,shutil
R=Path(__file__).resolve().parents[4];E=R/'ChatGPT/world_model/evidence';B=E/'LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def publish(p,raw):
 tmp=p.with_name(p.name+'.qualification-close-tmp')
 with tmp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
 os.replace(tmp,p)
def save(p,j):
 old=p.read_bytes() if p.exists() else b'';nl='\r\n' if b'\r\n' in old else '\n';publish(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+(json.dumps(j,indent=2,ensure_ascii=False)+'\n').replace('\n',nl).encode())
lp=B/'repair25_approved_cycle_20261101.json';rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json';j=read(lp);ret=read(rp);assert len(j['owners'])==586 and j['candidate_attempts_used']==7
fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109'];assert cl['owned_seconds_remaining']==1623.31 and cl['comparison_layouts_remaining']==6 and cl['new_output_bytes_remaining']==1096663428
test=read(B/'district_qualification_contracts_20261111/out/REPORT.json');proof=read(B/'district_qualification_verify_20261111/out/REPORT.json');review=read(B/'district_qualification_capacity_r2_20261111/out/REPORT.json');plates=read(B/'district_qualification_plates_r2_20261111/out/PLATES.json');assert test['passed'] and test['tests_run']==292 and not test['skipped'] and proof['passed'] and plates['total_round_layouts']==5
already={str(Path(o['result']).resolve()) for o in j['owners']};owners=[]
for start in sorted(E.glob('district_qualification*_owner.start.json')):
 p=start.with_name(start.name.replace('.start.json','.result.json'));assert p.exists(),str(start)
 assert str(p.resolve()) not in already
 r=read(p);assert r['accounting']['active_processes']==0 and isinstance(r['elapsed_seconds'],(int,float))
 owners.append(dict(result=str(p),seconds=r['elapsed_seconds'],state=r['state'],active_processes=0,peak_memory_bytes=r['accounting'].get('reported_peak_job_memory_bytes'),charge_basis='measured owner elapsed'))
assert len(owners)==18,len(owners)
unowned=.3806832+8.8;used=sum(o['seconds'] for o in owners);charged=used+unowned;assert charged<1623.31;remaining=round(1623.31-charged,2)
O=B/'district_qualification_checkpoint_20261111';O.mkdir();stamp=datetime.datetime.now(datetime.timezone.utc).isoformat();first=min(datetime.datetime.fromisoformat(read(Path(o['result']).with_name(Path(o['result']).name.replace('.result.json','.start.json')))['written_utc']) for o in owners);wall=(datetime.datetime.fromisoformat(stamp)-first).total_seconds()
docs=['AGENTS.md','CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md'];handoff=R/'CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md';plan=R/'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md'
for i,p in enumerate([lp,rp,handoff,plan]+[R/d for d in docs]):shutil.copy2(p,O/f'before_{i}_{p.name}')
pointer=f'**11 November - priority qualification evidence checkpoint.** The author\'s "proceed" released the bounded source round, not admission. Uruguay adds 104.981250 km2 of raw numeric support; all 60 original contributors use native 2.5 m with no overviews, and one 220-cell native overlap witness has 0.026721 m p95 difference. The exact 578.805625 km2 candidate remains held; a separate 771.286250 km2 capacity diagnostic would still leave 82.516875 km2 short before qualification/selection losses. A1 admission stays 6,920.196875 km2, short by 853.803125 km2, USGS 92.72 percent. Haiti has 213.355625 km2 of non-water zeros outside the catalogue footprint and 44.676875 km2 inside; licence and datum remain unresolved. Papua\'s four empty tiles remain unresolved. Raw material remains in 23/23 banks, not qualified-bank completion. All 18 owners are closed; {remaining:.2f} owned seconds remain. Five layouts charged including two replacements: 106/107, one remains; attempts 7/14. Independent custody checks passed; 292 local tests, zero skips. Record, final plates and access questions: ChatGPT/world_model/PRIORITY_SOURCE_QUALIFICATION_2026-11-11.md. No new source admission, calibrated weights, composition, fitting, footprint moves or stereo production.'
for d in docs:
 p=R/d;publish(p,pointer.encode()+b'\n\n'+p.read_bytes())
publish(handoff,handoff.read_bytes().replace(b'section 25 is current',b'section 26 is current')+('\n## 26. Priority qualification evidence, 11 November\n\n'+pointer+'\n').encode());publish(plan,plan.read_bytes()+('\n## Priority qualification checkpoint, 11 November\n\n'+pointer+'\n').encode())
record=R/'ChatGPT/world_model/PRIORITY_SOURCE_QUALIFICATION_2026-11-11.md';publish(record,record.read_bytes()+('\n## Verified close\n\n'+pointer+'\n').encode());record_base=record.read_bytes()
save(O/'REVIEW.json',dict(status='QUALIFICATION_INCOMPLETE_NO_NEW_ADMISSION',approval=str(B/'priority_qualification_approval_20261111/APPROVAL.json'),retained_mask_path=review['kept_mask_path'],retained_mask_sha256=review['kept_mask_sha256'],plates=plates['plates'],new_numeric_uruguay_km2=104.98125,retained_candidate_km2=578.805625,diagnostic_capacity_km2=771.28625,diagnostic_shortfall_km2=82.516875,newly_admitted_area_km2=0,questions_record=str(record.relative_to(R)),tests=292,skips=0))
attribution='# Plate attribution and limits\n\n© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium. CC BY 4.0; https://doi.org/10.5281/zenodo.7254221. Cropped/reprojected cover and Sentinel-2 composite imagery with diagnostic overlays. Uruguay IDE national MDT and 2017-2018 orthophotos. Elevation: BIG DEMNAS and HaitiData/World Bank via OpenTopography. See PRIORITY_SOURCE_QUALIFICATION_2026-11-11.md for support, dates, unresolved licence/datum and qualification limits. Keep this attribution with exported plates. No new source admission.\n'
for p in [O/'ATTRIBUTION.md',B/'district_qualification_plates_20261111/out/ATTRIBUTION.md',B/'district_qualification_plates_r2_20261111/out/ATTRIBUTION.md']:publish(p,attribution.encode())
j['owners'].extend(owners);j['new_owned_seconds']+=used;j['unowned_failed_launch_seconds']+=unowned;j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds'];j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged'];fp['charged_seconds_this_cycle']+=charged;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+charged,2);cl['owned_seconds_remaining']=remaining;al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+charged,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-charged,2);cl['comparison_layouts_used_cumulative']+=5;cl['comparison_layouts_remaining']=1;cl['layout_note']+=' | 11 Nov qualification: three first plates plus two corrections, five charged; three final plates, one layout remains.'
files=set(O.rglob('*'))
for pattern in ['district_qualification*20261111','priority_qualification*20261111*']:
 for campaign in B.glob(pattern):files.update(campaign.rglob('*'))
files.update(E.glob('district_qualification*_owner.*'));scratch=R/'v3_new_world/modeling/scripts/_scratch'
for pattern in ['priority_*20261111*.py','qualification_*20261111*.py','*qualification*20261111.py','*qualification*20261111_r2.py','make_etopo_windows_v11.py']:files.update(scratch.glob(pattern))
files.update([record,R/'v3_new_world/modeling/scripts/c1_etopo_windows_v11.py',R/'ChatGPT/world_model/tests/test_raw_gis_windows_https.py']);prior=set()
for inv in j['new_payload_inventories']:
 p=Path(inv)
 if p.exists():prior.update(str(Path(x['path']).resolve()) for x in read(p).get('files',[]))
new=[dict(path=str(p.resolve()),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files) if p.is_file() and str(p.resolve()) not in prior];payload=sum(x['bytes'] for x in new);ip=O/'RETENTION.json';sp=O/'CHECKPOINT.json';se=dict(path=str(sp.resolve()),bytes=0,sha256='0'*64)
inv=dict(written_utc=stamp,kind='priority-qualification-checkpoint',files=new+[se],new_file_count=len(new)+2,inventory_bytes=0,new_payload_bytes=payload,active_owners_uncharged=[],excluded='Previously charged paths, existing document/state rewrites and Git objects; retained payload, not transient network buffers or sampled I/O.')
for _ in range(12):
 charge=payload+inv['inventory_bytes']+se['bytes'];tail=f'\nWall-clock spent: {wall:.2f} seconds from first owner to close; later Git/CI excluded.\nCompute and disk consumed: {used:.6f} measured owned seconds plus {unowned:.7f} failed-launch seconds (8.8 conservatively bounded); {charge:,} new retained bytes.\nFiles added: {len(new)+2} path-deduplicated inventoried files; five layouts including two replacements, zero terrain attempts.\nProduct value: clearer source coverage, native-support and seam evidence, measured capacity, and reviewable qualification gaps; no unqualified terrain admitted.\n'
 publish(record,record_base+tail.encode());entry=next(x for x in new if x['path']==str(record.resolve()));entry.update(bytes=record.stat().st_size,sha256=sha(record));payload=sum(x['bytes'] for x in new)
 summary=dict(owners_charged=len(owners),owned_seconds_charged=used,unowned_failed_launch_seconds=unowned,wall_seconds_to_checkpoint=wall,remaining_seconds=remaining,new_bytes=charge,remaining_bytes=cl['new_output_bytes_remaining']-charge,retention_bytes_since_audit=ret['new_payload_bytes_since_audit']+charge,active_owners_uncharged=[],layouts_used=5,layouts_remaining=1,newly_admitted_area_km2=0,tests=292,skips=0)
 raw=(json.dumps(summary,indent=2,ensure_ascii=False)+'\n').encode();se.update(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest());inv['new_payload_bytes']=payload+inv['inventory_bytes']+len(raw);save(ip,inv);size=ip.stat().st_size
 if size==inv['inventory_bytes'] and charge==inv['new_payload_bytes']:break
 inv['inventory_bytes']=size
else:raise AssertionError('Inventory size did not stabilize')
publish(sp,raw);charge=inv['new_payload_bytes'];assert charge<500_000_000 and ip.stat().st_size==inv['inventory_bytes'];j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['status']='PRIORITY_QUALIFICATION_INCOMPLETE_NO_NEW_ADMISSION';j['written_utc']=stamp;j['priority_qualification_checkpoint_20261111']=dict(owners=owners,owned_seconds_charged=used,unowned_failed_launch_seconds=unowned,inventory=str(ip),tests=292,skips=0,terrain_attempts=0,layouts=5,review=str(O/'REVIEW.json'),active_owners_uncharged=[],qualified_new_sources=0);j['qualification_round_20261110']['next']='Preserve admitted and retained candidate masks. Complete source screening/access/DSM calibration within the authoritative remaining envelope; see PRIORITY_SOURCE_QUALIFICATION_2026-11-11.md. No composition or fitting.'
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes'] and cl['new_output_bytes_remaining']>=0;save(lp,j);ret['new_payload_bytes_since_audit']+=charge;ret['current_free_disk_bytes']=free;ret['written_utc']=stamp;ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=inv['new_file_count'],written_utc=stamp));save(rp,ret);assert summary['remaining_bytes']==cl['new_output_bytes_remaining'];print(json.dumps(summary,indent=2))
