"""Close alternate-source collection with the previous atomic accounting recipe.
REUSE: close_district_collection_20261110.py; guard checkpoint 568 and charge
only new owners and path-deduplicated payloads. No scientific admission.
"""
from pathlib import Path
import datetime,hashlib,json,os,shutil
R=Path(__file__).resolve().parents[4];E=R/'ChatGPT/world_model/evidence';B=E/'LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def publish(p,raw):
 tmp=p.with_name(p.name+'.alternatives-close-tmp')
 with tmp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
 os.replace(tmp,p)
def save(p,j):
 old=p.read_bytes() if p.exists() else b'';nl='\r\n' if b'\r\n' in old else '\n'
 publish(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+(json.dumps(j,indent=2,ensure_ascii=False)+'\n').replace('\n',nl).encode())
lp=B/'repair25_approved_cycle_20261101.json';rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json';j=read(lp);ret=read(rp)
assert len(j['owners'])==568 and j['candidate_attempts_used']==7
fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
assert cl['owned_seconds_remaining']==884.26 and cl['comparison_layouts_remaining']==3
snap=read(B/'district_snapshot_r7_20261111/out/SNAPSHOT.json');verify=read(B/'district_final_readback_r5_20261111/out/REPORT.json')
count=sum(v['numeric_windows_or_fragments'] for v in snap['banks'].values());populated=snap['banks_with_any_numeric_including_A1']
assert verify['passed'] and verify['checked']==count+len(snap['additional_reads'])
test=read(B/'district_demnas_contracts_20261111/out/REPORT.json');assert test['passed'] and test['tests_run']==290 and not test['skipped']
already={str(Path(o['result']).resolve()) for o in j['owners']};owners=[];active=[]
for start in sorted(E.glob('district_*_owner.start.json')):
 p=start.with_name(start.name.replace('.start.json','.result.json'))
 if not p.exists():active.append(str(start.relative_to(R)));continue
 if str(p.resolve()) in already:continue
 r=read(p);assert r['accounting']['active_processes']==0
 owners.append(dict(result=str(p),seconds=r['elapsed_seconds'],state=r['state'],active_processes=0,peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes']))
assert not active,active
O=B/'district_demnas_checkpoint_20261111';O.mkdir();stamp=datetime.datetime.now(datetime.timezone.utc).isoformat()
first=min(datetime.datetime.fromisoformat(read(Path(o['result']).with_name(Path(o['result']).name.replace('.result.json','.start.json')))['written_utc']) for o in owners)
wall_seconds=(datetime.datetime.fromisoformat(stamp)-first).total_seconds()
docs=['AGENTS.md','CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md']
handoff=R/'CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md';plan=R/'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md'
for i,p in enumerate([lp,rp,handoff,plan]+[R/d for d in docs]):shutil.copy2(p,O/f'before_{i}_{p.name}')
used=sum(o['seconds'] for o in owners);remaining=round(cl['owned_seconds_remaining']-used,2);assert remaining>0
pointer=f'**11 November - DEMNAS recovery checkpoint.** {count} approved new rows now retain numeric windows or fragments across {populated-1} new banks, plus the eight confirmed A1 sources: material in {populated}/23 banks. Huge-T has {snap["banks"]["huge-T"]["numeric_windows_or_fragments"]}, large-T has {snap["banks"]["large-T"]["numeric_windows_or_fragments"]}, medium-T has {snap["banks"]["medium-T"]["numeric_windows_or_fragments"]}; these are raw counts, not qualified banks. No new source is admitted. A1 remains 6,920.196875 km2, short by 853.803125 km2, with USGS at 92.72 percent. All Codex-owned jobs are closed; recovered DEMNAS storage is conservatively charged, while author-run execution time remains unknown; {remaining:.2f} owned seconds remain. Attempts 7/14; layouts 98/101, three remain. Independent saved-grid verification: {verify["checked"]} passed. Full local suite: 290 tests, zero skips. Source evidence, limitations, registered DEMNAS download plan and continuation questions: ChatGPT/world_model/DISTRICT_ALPINE_CONTINUATION_2026-11-11.md. Haiti and calibrated DSM confidence approvals remain effective; calibration, qualification and confirm plates remain required. No composition, fitting, other footprint moves or stereo production is released.'
for d in docs:
 p=R/d;publish(p,pointer.encode()+b'\n\n'+p.read_bytes())
publish(handoff,handoff.read_bytes().replace(b'section 23 is current',b'section 24 is current')+('\n## 24. DEMNAS recovery, 11 November\n\n'+pointer+'\n').encode())
raw=plan.read_bytes();crlf=raw.count(b'\r\n');publish(plan,raw+('\n## Alternate-source checkpoint, 11 November\n\n'+pointer+'\n').encode());assert plan.read_bytes().count(b'\r\n')==crlf
record=R/'ChatGPT/world_model/DISTRICT_ALPINE_CONTINUATION_2026-11-11.md';publish(record,record.read_bytes()+('\n## Resource close\n\n'+pointer+'\n').encode());record_base=record.read_bytes()
j['owners'].extend(owners);j['new_owned_seconds']+=used;j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds'];j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp['charged_seconds_this_cycle']+=used;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining'];cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+used,2);cl['owned_seconds_remaining']=remaining
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+used,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-used,2)
files=set(O.rglob('*'))
for campaign in B.glob('district_*20261111'):files.update(campaign.rglob('*'))
files.update(E.glob('district_*20261111_owner.*'))
scratch=R/'v3_new_world/modeling/scripts/_scratch'
for pattern in ['district_*20261111*.py','run_district_*20261111*.ps1','close_district_demnas_20261111.py','make_district_demnas_checkpoint_20261111.py','make_close_district_demnas_20261111.py']:files.update(scratch.glob(pattern))
files.update((R/'ChatGPT/world_model/.local/demnas_arcgis_tool_review_20261111').glob('*.zip'))
q=read(B/'district_demnas_recovery_20261111/out/papua_mamberamo_hills.READBACK.json')
external=q['source_inventory'];external_bytes=sum(m['bytes'] for m in external)
for m in external:
 p=Path(m['path']);assert p.stat().st_size==m['bytes'] and sha(p)==m['sha256'];files.add(p)
files.add(record);prior=set()
for inv in j['new_payload_inventories']:
 p=Path(inv)
 if p.exists():prior.update(str(Path(x['path']).resolve()) for x in read(p).get('files',[]))
new=[dict(path=str(p.resolve()),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files) if p.is_file() and str(p.resolve()) not in prior]
payload=sum(x['bytes'] for x in new);ip=O/'RETENTION.json';sp=O/'CHECKPOINT.json';se=dict(path=str(sp.resolve()),bytes=0,sha256='0'*64)
inv=dict(written_utc=stamp,kind='district-demnas-recovery-checkpoint',files=new+[se],new_file_count=len(new)+2,inventory_bytes=0,new_payload_bytes=payload,active_owners_uncharged=[],external_first_inventory_bytes=external_bytes,external_new_fraction_known=False,external_execution_seconds_known=False,external_charge_basis='Conservative full non-lock GDB inventory; pre-existing portion unknown, not a measured creation total.')
for _ in range(12):
 charge=payload+inv['inventory_bytes']+se['bytes']
 tail=f'\nWall-clock spent: {wall_seconds:.2f} seconds from first acquisition owner start to this checkpoint.\nCompute and disk consumed: {used:.6f} owned seconds; {charge:,} newly inventoried bytes including the conservative external geodatabase charge and this checkpoint.\nFiles added: {len(new)+2:,} path-deduplicated payload files, individually inventoried; file count is audit information only.\nProduct value: recovered partial Mamberamo data, independently verified empty tiles and raw material in all approved banks, toward varied district generators; no terrain admitted.\n'
 publish(record,record_base+tail.encode());entry=next(x for x in new if x['path']==str(record.resolve()));entry.update(bytes=record.stat().st_size,sha256=sha(record));payload=sum(x['bytes'] for x in new)
 summary=dict(owners_charged=len(owners),owned_seconds=used,wall_seconds_to_checkpoint=wall_seconds,remaining_seconds=remaining,new_bytes=charge,remaining_bytes=cl['new_output_bytes_remaining']-charge,retention_bytes_since_audit=ret['new_payload_bytes_since_audit']+charge,active_owners_uncharged=[],layouts_remaining=3,all_banks_complete=False,external_first_inventory_bytes=external_bytes,external_new_fraction_known=False,external_execution_seconds_known=False)
 raw=(json.dumps(summary,indent=2,ensure_ascii=False)+'\n').encode();se.update(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest());inv['new_payload_bytes']=payload+inv['inventory_bytes']+len(raw);save(ip,inv);size=ip.stat().st_size
 if size==inv['inventory_bytes'] and charge==inv['new_payload_bytes']:break
 inv['inventory_bytes']=size
else:raise AssertionError('Inventory/summary size did not stabilize')
publish(sp,raw);assert ip.stat().st_size==inv['inventory_bytes'];charge=inv['new_payload_bytes']
assert used<=650 and charge-external_bytes<=300_000_000, 'Round reservation exceeded'
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['status']='DEMNAS_PARTIAL_RECOVERED_ALL_BANKS_HAVE_RAW_MATERIAL';j['written_utc']=stamp
j['district_demnas_checkpoint_20261111']=dict(owners=owners,owned_seconds=used,inventory=str(ip),tests=290,skips=0,verified_grids=verify['checked'],terrain_attempts=0,layouts=0,active_owners_uncharged=[],qualified_new_sources=0,scope_banks=23,banks_with_any_numeric=populated,numeric_new_sources=count,all_banks_complete=False)
j['qualification_round_20261110']['next']='Preserve eight confirmed masks. Qualify new sources before confirm plates; resolve registered access and remaining gaps in DISTRICT_ALPINE_CONTINUATION_2026-11-11.md. No composition or fitting.'
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes'] and cl['new_output_bytes_remaining']>=0;save(lp,j)
ret.setdefault('conservative_external_inventory_notes',[]).append(dict(inventory=str(ip),bytes=external_bytes,new_fraction_known=False,reason='First inspection after author-controlled DEMNAS download and crash; unknown pre-existing GDB fraction conservatively charged.'))
ret['new_payload_bytes_since_audit']+=charge;ret['current_free_disk_bytes']=free;ret['written_utc']=stamp;ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=inv['new_file_count'],written_utc=stamp));save(rp,ret)
assert summary['remaining_bytes']==cl['new_output_bytes_remaining'];print(json.dumps(summary,indent=2))
