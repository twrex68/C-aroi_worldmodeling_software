"""Close the priority review by extending close_district_demnas_20261111.py.
REUSE CHECK: same atomic ledger/snapshot and converged inventory recipe. The
new case is an interrupted owner charged at its wall ceiling, with actual
elapsed/peak left unknown. All three layouts, including the flawed one, count.
"""
from pathlib import Path
import datetime,hashlib,json,os,shutil
R=Path(__file__).resolve().parents[4];E=R/'ChatGPT/world_model/evidence';B=E/'LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def publish(p,raw):
 tmp=p.with_name(p.name+'.priority-close-tmp')
 with tmp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
 os.replace(tmp,p)
def save(p,j):
 old=p.read_bytes() if p.exists() else b'';nl='\r\n' if b'\r\n' in old else '\n';publish(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+(json.dumps(j,indent=2,ensure_ascii=False)+'\n').replace('\n',nl).encode())
lp=B/'repair25_approved_cycle_20261101.json';rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json';j=read(lp);ret=read(rp);assert len(j['owners'])==575 and j['candidate_attempts_used']==7
fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109'];assert cl['owned_seconds_remaining']==776.94 and cl['comparison_layouts_remaining']==3
test=read(B/'district_priority_contracts_r2_20261111/out/REPORT.json');proof=read(B/'district_priority_verify_20261111/out/REPORT.json');review=read(B/'district_priority_masks_20261111/out/READBACK.json');plates=read(B/'district_priority_plates_20261111/out/PLATES.json');assert test['passed'] and test['tests_run']==290 and not test['skipped'] and proof['passed']
already={str(Path(o['result']).resolve()) for o in j['owners']};owners=[]
for start in sorted(set(E.glob('district_*_owner.start.json'))|set(E.glob('priority_*_owner.start.json'))):
 p=start.with_name(start.name.replace('.start.json','.result.json'));assert p.exists(),str(start)
 if str(p.resolve()) in already:continue
 r=read(p);assert r['accounting']['active_processes']==0;seconds=r['elapsed_seconds'];basis='measured owner elapsed'
 if seconds is None:assert r['state']=='HOST_INTERRUPTED' and r['reconciled_after_host_event'];seconds=read(start)['limits']['wall_seconds'];basis='conservative full wall allowance; actual elapsed and peak unknown'
 owners.append(dict(result=str(p),seconds=seconds,state=r['state'],active_processes=0,peak_memory_bytes=r['accounting'].get('reported_peak_job_memory_bytes'),charge_basis=basis))
assert len(owners)==11,len(owners)
unowned=.3408603;used=sum(o['seconds'] for o in owners);charged=used+unowned;assert charged<650;remaining=round(776.94-charged,2)
O=B/'district_priority_checkpoint_20261111';O.mkdir();stamp=datetime.datetime.now(datetime.timezone.utc).isoformat();first=min(datetime.datetime.fromisoformat(read(Path(o['result']).with_name(Path(o['result']).name.replace('.result.json','.start.json')))['written_utc']) for o in owners);wall=(datetime.datetime.fromisoformat(stamp)-first).total_seconds()
docs=['AGENTS.md','CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md'];handoff=R/'CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md';plan=R/'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md'
for i,p in enumerate([lp,rp,handoff,plan]+[R/d for d in docs]):shutil.copy2(p,O/f'before_{i}_{p.name}')
pointer=f'**11 November - A1 expansion and priority review checkpoint.** The author authorized the final three layouts; all are prepared and charged, layouts 101/101, zero remain. Uruguay has 578.805625 km2 of provisional additional candidate area, not admitted; if qualified and confirmed, A1 would still lack 274.997500 km2 and USGS would supply 85.56 percent. Current admission remains 6,920.196875 km2, deficit 853.803125 km2, USGS 92.72 percent. Papua\'s four empty tiles remain unresolved despite the author\'s "no errors reported"; Haiti has 258.032500 km2 of zero heights outside mapped water. Raw collection remains 173 new rows plus eight accepted A1 sources, material in 23/23 banks, not qualified-bank completion. All 11 new owners are closed; the interrupted owner is conservatively charged at 180 seconds, actual timing unknown. {remaining:.2f} owned seconds remain; attempts 7/14. Independent saved-mask/source checks passed; 290 local tests, zero skips. Review plates, exact exclusions, qualification gaps and three continuation questions: ChatGPT/world_model/PRIORITY_SOURCE_REVIEW_2026-11-11.md. Existing Haiti and calibrated DSM-confidence approvals stand. No composition, fitting, source admission, new footprint moves or stereo production is released.'
for d in docs:
 p=R/d;publish(p,pointer.encode()+b'\n\n'+p.read_bytes())
publish(handoff,handoff.read_bytes().replace(b'section 24 is current',b'section 25 is current')+('\n## 25. A1 expansion and priority review, 11 November\n\n'+pointer+'\n').encode());publish(plan,plan.read_bytes()+('\n## Priority review checkpoint, 11 November\n\n'+pointer+'\n').encode())
record=R/'ChatGPT/world_model/PRIORITY_SOURCE_REVIEW_2026-11-11.md';publish(record,record.read_bytes()+('\n## Verified close\n\n'+pointer+'\n').encode());record_base=record.read_bytes()
review_state=dict(status='AUTHOR_REVIEW_PENDING_NO_NEW_ADMISSION',author_preparation_approval='yes, proceed with the three remaining review layouts for the A1 expansion and priority source checks',author_demnas_evidence='no errors reported for those four',mask_path=review['mask_path'],mask_sha256=review['mask_sha256'],plates=plates['plates'],accepted_mask_sha256=review['accepted_mask_sha256'],candidate_addition_km2=review['proposed_A1_extra_km2'],potential_shortfall_km2=review['potential_shortfall_km2'],newly_admitted_area_km2=0,questions_record=str(record.relative_to(R)),tests=290,skips=0)
save(O/'REVIEW.json',review_state)
publish(O/'ATTRIBUTION.md',b'# Plate attribution\n\n'+('Both final plates: © ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium. CC BY 4.0. Zanaga et al. (2022), https://doi.org/10.5281/zenodo.7254221. Cropped/reprojected classifications and exclusion overlays. Imagery: NASA GIBS Landsat WELD. Elevation: Uruguay IDE national MDT, BIG DEMNAS, HaitiData/World Bank via OpenTopography. See PRIORITY_SOURCE_REVIEW_2026-11-11.md for limitations and provider links. Keep this attribution with exported plates.\n').encode())
j['owners'].extend(owners);j['new_owned_seconds']+=used;j['unowned_failed_launch_seconds']+=unowned;j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds'];j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged'];fp['charged_seconds_this_cycle']+=charged;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+charged,2);cl['owned_seconds_remaining']=remaining;al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+charged,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-charged,2);cl['comparison_layouts_used_cumulative']+=3;cl['comparison_layouts_remaining']=0;cl['layout_note']+=' | 11 Nov priority review: one screening diagnostic with overlapping caption retained, one clean Uruguay proposal and one paired Papua/Haiti review; all three charged, zero remain.'
files=set(O.rglob('*'))
for pattern in ['district_priority*20261111','priority_source*20261111']:
 for campaign in B.glob(pattern):files.update(campaign.rglob('*'))
for pattern in ['district_priority*20261111_owner.*','priority_source*20261111_owner.*']:files.update(E.glob(pattern))
scratch=R/'v3_new_world/modeling/scripts/_scratch'
for pattern in ['priority_*20261111*.py','qualification_*20261111*.py','verify_qualification_masks_20261111.py','close_priority_review_20261111.py']:files.update(scratch.glob(pattern))
files.add(record);prior=set()
for inv in j['new_payload_inventories']:
 p=Path(inv)
 if p.exists():prior.update(str(Path(x['path']).resolve()) for x in read(p).get('files',[]))
new=[dict(path=str(p.resolve()),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files) if p.is_file() and str(p.resolve()) not in prior];payload=sum(x['bytes'] for x in new);ip=O/'RETENTION.json';sp=O/'CHECKPOINT.json';se=dict(path=str(sp.resolve()),bytes=0,sha256='0'*64)
inv=dict(written_utc=stamp,kind='priority-review-checkpoint',files=new+[se],new_file_count=len(new)+2,inventory_bytes=0,new_payload_bytes=payload,active_owners_uncharged=[],excluded='Previously charged paths, existing document/state rewrites and Git objects; retained payload, not transient network buffers or sampled I/O.')
for _ in range(12):
 charge=payload+inv['inventory_bytes']+se['bytes'];tail=f'\nWall-clock spent: {wall:.2f} seconds from first context owner to close; later Git/CI is excluded.\nCompute and disk consumed: {used:.6f} owned seconds charged, including 180 conservative unknown-duration seconds, plus {unowned:.7f} failed-launch seconds; {charge:,} new retained bytes.\nFiles added: {len(new)+2} path-deduplicated inventoried payload files; three layouts charged, zero terrain attempts.\nProduct value: reviewable Uruguay capacity and exclusions plus visible Papua/Haiti gaps; accepted terrain remains intact and no unqualified area is admitted.\n'
 publish(record,record_base+tail.encode());entry=next(x for x in new if x['path']==str(record.resolve()));entry.update(bytes=record.stat().st_size,sha256=sha(record));payload=sum(x['bytes'] for x in new)
 summary=dict(owners_charged=len(owners),owned_seconds_charged=used,unowned_failed_launch_seconds=unowned,unknown_duration_charge_seconds=180,wall_seconds_to_checkpoint=wall,remaining_seconds=remaining,new_bytes=charge,remaining_bytes=cl['new_output_bytes_remaining']-charge,retention_bytes_since_audit=ret['new_payload_bytes_since_audit']+charge,active_owners_uncharged=[],layouts_used=3,layouts_remaining=0,newly_admitted_area_km2=0,tests=290,skips=0)
 raw=(json.dumps(summary,indent=2,ensure_ascii=False)+'\n').encode();se.update(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest());inv['new_payload_bytes']=payload+inv['inventory_bytes']+len(raw);save(ip,inv);size=ip.stat().st_size
 if size==inv['inventory_bytes'] and charge==inv['new_payload_bytes']:break
 inv['inventory_bytes']=size
else:raise AssertionError('Inventory size did not stabilize')
publish(sp,raw);charge=inv['new_payload_bytes'];assert charge<300_000_000 and ip.stat().st_size==inv['inventory_bytes'];j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['status']='PRIORITY_REVIEW_PENDING_NO_NEW_ADMISSION';j['written_utc']=stamp;j['priority_review_checkpoint_20261111']=dict(owners=owners,owned_seconds_charged=used,unowned_failed_launch_seconds=unowned,inventory=str(ip),tests=290,skips=0,terrain_attempts=0,layouts=3,review=str(O/'REVIEW.json'),active_owners_uncharged=[],qualified_new_sources=0);j['qualification_round_20261110']['next']='Preserve accepted masks. Author reviews the new priority plates; source qualification and additional layout allowance remain open. See PRIORITY_SOURCE_REVIEW_2026-11-11.md. No composition or fitting.'
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes'] and cl['new_output_bytes_remaining']>=0;save(lp,j);ret['new_payload_bytes_since_audit']+=charge;ret['current_free_disk_bytes']=free;ret['written_utc']=stamp;ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=inv['new_file_count'],written_utc=stamp));save(rp,ret);assert summary['remaining_bytes']==cl['new_output_bytes_remaining'];print(json.dumps(summary,indent=2))
