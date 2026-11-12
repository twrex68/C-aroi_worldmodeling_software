"""Close approved retained-source review using exact receipts and inventory.
REUSE CHECK: prior fixed-point payload accounting and immutable before-ledgers.
"""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil
R=Path(__file__).resolve().parents[4];E=R/'ChatGPT/world_model/evidence';B=E/'LP_R04_20261025';S=R/'v3_new_world/modeling/scripts/_scratch'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def publish(p,raw):
 temp=p.with_name(p.name+'.retained-close.tmp')
 with temp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
 os.replace(temp,p)
def save(p,obj):
 old=p.read_bytes() if p.exists() else b'';s=json.dumps(obj,indent=2,ensure_ascii=False)+'\n'
 if b'\r\n' in old:s=s.replace('\n','\r\n')
 publish(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+s.encode())
lp=B/'repair25_approved_cycle_20261101.json';rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j,ret=read(lp),read(rp);fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==759 and cl['owned_seconds_remaining']==3590.31 and cl['new_output_bytes_remaining']==5410983087
assert cl['comparison_layouts_remaining']==2 and al['comparison_layouts_cumulative_ceiling']==122
names=['retained_southland_features_20261112','retained_source_packages_20261112','retained_source_verify_20261112','retained_source_plates_20261112','retained_source_tests_20261112']
files=set();owners=[]
for name in names:
 p=E/(name+'_owner.result.json');r=read(p)
 assert r['state']=='WORKER_EXITED' and r['exit_code']==0 and r['accounting']['active_processes']==0
 assert not any(x['result']==str(p) for x in j['owners'])
 owners.append(dict(result=str(p),seconds=r['elapsed_seconds'],state=r['state'],active_processes=0,peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes']))
 st=read(E/(name+'_owner.start.json'));parent=Path(st['work']).parent;assert parent.is_relative_to(B)
 files.update(parent.rglob('*'));files.update(E.glob(name+'_owner.*'))
assert read(E/(names[-1]+'_owner.start.json'))['limits']['wall_seconds']==300
tests=read(B/'rst12/out/TESTS.json');assert tests['passed'] and tests['tests_run']==318 and not tests['skipped']
for x in tests['test_sources']:assert sha(R/'ChatGPT/world_model'/x['path'])==x['sha256']
assert read(B/'rsv12/out/REPORT.json')['passed']
pr=read(B/'rsp12/out/REPORT.json');plates=pr['plates'];assert pr['layouts']==2 and len(plates)==2
for p in plates:
 assert sha(R/p['path'])==p['sha256']
 for x in p['inputs']:assert sha(R/x['path'])==x['sha256']
assert owners[0]['seconds']+owners[1]['seconds']+1<300 and owners[2]['seconds']<100 and owners[3]['seconds']<60 and owners[4]['seconds']<300
owned=sum(x['seconds'] for x in owners);charge_seconds=owned+1;remaining=round(3590.31-charge_seconds,2)
stamp=datetime.now(timezone.utc).isoformat();O=B/'retained_review_checkpoint_20261112';O.mkdir()
for i,p in enumerate((lp,rp)):shutil.copy2(p,O/f'before_{i}_{p.name}')
save(O/'PREOWNER_REFUSAL.json',dict(tool_chunk='93a3a5',reported_wall_seconds=.8167376,charged_seconds=1,
 error='absolute executable required after --',worker_started=False,remedy='Use resolved absolute interpreter and paths; successful owner receipt retained.'))
record=R/'ChatGPT/world_model/RETAINED_SOURCE_REVIEW_2026-11-12.md'
pointer=('**12 November - approved retained-source reviews complete.** Two inspected layouts show candidate landscapes after exact quality holds: Cordoba 1,240.659375 km2, Guadalete 1,096.086250 km2, Southland 1,988.540625 km2. Guadalete closes its preliminary size shortfall using existing strips; no prior exclusion was weakened. Southland roles separate 322.378750 km2 rolling apron from lowland/transition and structural-hill context, with mapped works screened. No new sample/bank qualification or source admission. '
 f'All five owners closed; one pre-owner refusal charged at one second. {remaining:.2f} owned seconds remain. Full local suite: 318 tests, zero skips, under the approved 300-second wall cap. Two layouts charged, 122/122, zero remain; attempts 7/14. '
 'Exact approval, results, limitations and author review gate: ChatGPT/world_model/RETAINED_SOURCE_REVIEW_2026-11-12.md. Next: author review of the three study windows/roles/holds, then all-bank evidence integration and diversity checks. No additional resources requested; no fitting or generation released.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
 p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
 publish(p,bom+pointer.encode()+nl*2+raw[len(bom):])
base=record.read_bytes()+('\n## Closed resource record\n\n'+pointer+'\n').encode();publish(record,base)
(O/'PR_BODY.md').write_text('Recovers additional already-held Spanish source context without changing old exclusions, closing Guadalete\'s preliminary 1,000 km2 sample-size shortfall. Candidate landscape area is 1,240.659375 km2 for Cordoba and 1,096.086250 km2 for Guadalete. Southland retains 1,988.540625 km2 after mapped-work screens, with rolling apron, lowland transitions and structural hills kept distinct.\n\nRecords the author-approved two layouts and 300-second local test cap. Both review layouts are inspected and ready for author review; no new reference sample or bank is claimed qualified. Terrain heights, old masks and physical sample identities remain unchanged. No new elevation acquisition.\n\nValidation: independent all-source-cell/image mapping for Spain; an independent disk-convolution check of all four million Southland hold cells; six complete council queries checked against object IDs. Complete local suite: 318 tests, zero skips, under the 300-second owner cap. Five owners and one pre-owner refusal closed and charged.\n\nGenerated with Codex.\n',encoding='utf-8')
files.update(R/x for x in docs+['README.md','ChatGPT/world_model/TESTING.md']);files.add(record)
for name in ['approve_retained_review_20261112','retained_southland_features_20261112','retained_source_packages_20261112','verify_retained_sources_20261112','retained_source_plates_20261112','close_retained_review_20261112']:files.add(S/(name+'.py'))
files.update((B/'retained_review_approval_20261112').rglob('*'));files.update(O.rglob('*'))
entries=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files) if p.is_file()]
ip=O/'RETENTION.json';sp=O/'CHECKPOINT.json';size=charge=0
summary=dict(written_utc=stamp,owners_charged=5,owned_seconds=owned,preowner_seconds=1,total_charged_seconds=charge_seconds,
 remaining_seconds=remaining,local_test_wall_cap_seconds=300,test_owner_seconds=owners[-1]['seconds'],
 staged_integration_seconds_remaining=300-owners[-1]['seconds'],tests=318,skips=0,layouts_used=2,layouts_remaining=0,
 terrain_attempts_used=0,new_elevation_downloads=0,newly_qualified_examples=0,newly_qualified_banks=0,new_admission_km2=0,
 candidate_landscape_km2=dict(cordoba=1240.659375,guadalete=1096.086250,southland=1988.540625),plates=plates)
for _ in range(16):
 tail=f'\nWall-clock spent: five owned start/result receipts, plus the one-second pre-owner refusal; editing, review and Git/CI are separate.\nCompute and disk consumed: {charge_seconds:.6f} charged seconds; {charge:,} new bytes. Remaining: {remaining:.2f} seconds and {5410983087-charge:,} bytes.\nFiles added/accounted: {len(entries)+2} paths or versions; two layouts, zero terrain attempts.\nProduct value: recovered representative context, explicit Southland roles and known-work screens, exact preservation evidence and two author-review layouts.\n'
 publish(record,base+tail.encode());e=next(x for x in entries if x['path']==str(record));e.update(bytes=record.stat().st_size,sha256=sha(record))
 summary.update(new_bytes=charge,remaining_bytes=5410983087-charge);sr=(json.dumps(summary,indent=2)+'\n').encode()
 se=dict(path=str(sp),bytes=len(sr),sha256=hashlib.sha256(sr).hexdigest());total=sum(x['bytes'] for x in entries)+len(sr)+size
 save(ip,dict(written_utc=stamp,kind='approved-retained-source-review',files=entries+[se],inventory_bytes=size,new_payload_bytes=total,inventoried_path_count=len(entries)+2,active_owners_uncharged=[]))
 actual=ip.stat().st_size
 if actual==size and total==charge:break
 size=actual;charge=sum(x['bytes'] for x in entries)+len(sr)+actual
else:raise AssertionError('Inventory did not stabilize')
publish(sp,sr);assert charge<200000000
j['owners'].extend(owners);j['new_owned_seconds']+=owned;j['unowned_failed_launch_seconds']+=1
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds']
j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp['charged_seconds_this_cycle']+=charge_seconds;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+charge_seconds,2);cl['owned_seconds_remaining']=remaining
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+charge_seconds,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-charge_seconds,2)
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
cl['comparison_layouts_used_cumulative']+=2;cl['comparison_layouts_remaining']-=2;j['new_layouts']+=2
cl['layout_note']+=' | 12 Nov approved retained-source review: Spanish context and Southland role/works layouts completed and inspected; 122 used, zero remain.'
j['local_test_wall_seconds_cap']=300
j['qualification_round_20261110']['next']='Author review of exact representative landscape roles/holds, then bind evidence and reconcile all bank count/area/continental requirements. No new admission or terrain generation.'
j['retained_review_checkpoint_20261112']=dict(record=str(record),summary=str(sp),inventory=str(ip),plates=plates,new_qualified_examples=0,source_admission=False)
j['status']='RETAINED_SOURCE_LAYOUTS_READY_FOR_REVIEW';fp['status']=j['status'];j['written_utc']=stamp
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes'];save(lp,j)
ret['new_payload_bytes_since_audit']+=charge;ret['current_free_disk_bytes']=free;ret['written_utc']=stamp
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp))
assert ret['new_payload_bytes_since_audit']<50000000000;save(rp,ret)
print(json.dumps({k:v for k,v in summary.items() if k!='plates'},indent=2))
