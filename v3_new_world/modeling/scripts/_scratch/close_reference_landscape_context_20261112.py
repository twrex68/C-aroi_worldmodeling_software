"""Close the bounded retained-landscape review and its exact resource receipts.
REUSE CHECK: close_district_goals accounting, immutable before-ledgers and
fixed-point payload inventory. No numerical terrain operation or new approval.
"""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, os, shutil
R=Path(__file__).resolve().parents[4];E=R/'ChatGPT/world_model/evidence';B=E/'LP_R04_20261025';S=R/'v3_new_world/modeling/scripts/_scratch'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def publish(p,raw):
    temp=p.with_name(p.name+'.landscape-close.tmp')
    with temp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(temp,p)
def save(p,obj):
    old=p.read_bytes() if p.exists() else b'';s=json.dumps(obj,indent=2,ensure_ascii=False)+'\n'
    if b'\r\n' in old:s=s.replace('\n','\r\n')
    publish(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+s.encode())
lp=B/'repair25_approved_cycle_20261101.json';rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j,ret=read(lp),read(rp);fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==745 and cl['owned_seconds_remaining']==3981.88 and cl['new_output_bytes_remaining']==5563391541
assert cl['comparison_layouts_remaining']==4
names=['reference_landscape_context_20261112','reference_landscape_verify_20261112','reference_landscape_plates_20261112','reference_landscape_plates_r2_20261112','reference_landscape_tests_20261112']
files=set();owners=[]
for name in names:
    p=E/(name+'_owner.result.json');result=read(p)
    assert result['state'] in ('WORKER_EXITED','WORKER_FAILURE') and result['accounting']['active_processes']==0
    assert not any(row['result']==str(p) for row in j['owners'])
    assert result['exit_code']==(1 if name=='reference_landscape_plates_20261112' else 0)
    owners.append(dict(result=str(p),seconds=result['elapsed_seconds'],state=result['state'],active_processes=0,peak_memory_bytes=result['accounting']['reported_peak_job_memory_bytes']))
    start=read(E/(name+'_owner.start.json'));parent=Path(start['work']).parent
    assert parent.is_relative_to(B);files.update(parent.rglob('*'));files.update(E.glob(name+'_owner.*'))
tests=read(B/'lt12/out/TESTS.json');assert tests['passed'] and tests['tests_run']==318 and not tests['skipped']
for row in tests['test_sources']:assert sha(R/'ChatGPT/world_model'/row['path'])==row['sha256']
verify=read(B/'lv12/out/REPORT.json');assert verify['passed']
plates=[]
for folder in ('lp12','lp12r2'):
    report=read(B/f'{folder}/out/REPORT.json');assert report['layouts']==1
    for p in report['plates']:assert sha(R/p['path'])==p['sha256'];plates.append(p)
assert len(plates)==2
owned=sum(row['seconds'] for row in owners);remaining=round(3981.88-owned,2)
integration=read(B/'district_reference_checkpoint_20261112/CHECKPOINT.json')['staged_integration_seconds_remaining']-owners[-1]['seconds'];assert integration>=0
source_seconds=owned-owners[-1]['seconds'];assert source_seconds<270
O=B/'reference_landscape_checkpoint_20261112';O.mkdir();stamp=datetime.now(timezone.utc).isoformat()
for index,p in enumerate((lp,rp)):shutil.copy2(p,O/f'before_{index}_{p.name}')
record=R/'ChatGPT/world_model/REFERENCE_LANDSCAPE_CONTEXT_2026-11-12.md'
pointer=('**12 November - retained landscapes reviewed for district examples.** The corrected generator goal now has lossless context packages and two inspected review layouts for Southland, Uruguay, Cordoba and Guadalete. Complete projected source windows: Southland 2,500 km2 and each Spanish landscape 1,200 km2. Uruguay retains 1,494.802500 km2 numeric support, 1,356.120000 km2 image-supported, with gaps. Independent all-cell source/image readback and rectangle checks pass. These are unqualified mixed landscapes, not newly admitted A1 area; old fitting masks are unchanged. No new download or terrain run. '
    f'All five owners closed, including the retained text-overflow failure; {remaining:.2f} owned seconds remain. Full local suite: 318 tests, zero skips. Two layouts charged, 118/120, two remain; attempts 7/14. '
    'Record and both review plates: ChatGPT/world_model/REFERENCE_LANDSCAPE_CONTEXT_2026-11-12.md. Next: evidence-bound district/context roles, dated imagery and actual geographic variety, then measured collection gaps. No new permission or resource increase is requested for continued retained-source qualification; no representative bank or carver is certified complete.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    publish(p,bom+pointer.encode()+nl*2+raw[len(bom):])
base=record.read_bytes()+('\n## Verification and closure\n\n'+pointer+'\n\nThe complete required suite passed unchanged. This is software-contract verification, not scientific qualification of the landscapes. Original terrain and imagery remain local; Git tracks small reports, identities, recipes and the review record.\n').encode()
publish(record,base)
(O/'PR_BODY.md').write_text('Recovers representative landscape context from data already held, following the author\'s correction from Earth-patch fitting capacity to district-carver examples. Southland retains a complete 2,500 km2 window; Cordoba and Guadalete each retain 1,200 km2 through an exact grid join. Uruguay has 1,494.802500 km2 numeric coverage with explicit gaps. No elevation interpolation, new downloads or mask admission.\n\nTwo inspected layouts separate historical fitting masks from surrounding context. The record identifies mixed terrain, imagery limitations, water/works ambiguity and regional-diversity checks that still prevent sample qualification. README and continuation pointers distinguish representative landscape size from old fitting-mask area.\n\nValidation: independent all-cell elevation/validity/image readback, direct coordinate mapping of Spanish source cells, exhaustive rectangle oracle and geodesic frame-area checks. Full local suite: 318 tests, zero skips. Five owned jobs closed and charged, including one text-overflow failure; two completed layouts.\n\nGenerated with Codex.\n',encoding='utf-8')
files.update(R/p for p in docs+['README.md']);files.add(record)
files.update(S.glob('*reference_landscape*20261112*.py'));files.update(O.rglob('*'))
entries=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files) if p.is_file()]
ip=O/'RETENTION.json';sp=O/'CHECKPOINT.json';size=charge=0
summary=dict(written_utc=stamp,owners_charged=5,owned_seconds=owned,source_review_seconds=source_seconds,
    remaining_seconds=remaining,staged_integration_seconds_remaining=integration,tests=318,skips=0,
    retained_context_packages=4,complete_size_band_windows=3,newly_qualified_examples=0,newly_qualified_banks=0,
    layouts_used=2,layouts_remaining=2,terrain_attempts_used=0,new_downloads=0,new_admission_km2=0,plates=plates)
for _ in range(16):
    tail=f'\nWall-clock spent: see the five owned start/result receipts; editing, visual inspection and Git/CI are separate.\nCompute and disk consumed: {owned:.6f} owned seconds; {charge:,} new bytes. Remaining: {remaining:.2f} seconds and {5563391541-charge:,} bytes.\nFiles added/accounted: {len(entries)+2} paths or versions; two review layouts, zero terrain attempts.\nProduct value: four reusable source-context packages, independent all-cell preservation evidence and concrete landscape qualification gaps.\n'
    publish(record,base+tail.encode());entry=next(row for row in entries if row['path']==str(record));entry.update(bytes=record.stat().st_size,sha256=sha(record))
    summary.update(new_bytes=charge,remaining_bytes=5563391541-charge)
    sr=(json.dumps(summary,indent=2)+'\n').encode();se=dict(path=str(sp),bytes=len(sr),sha256=hashlib.sha256(sr).hexdigest())
    total=sum(row['bytes'] for row in entries)+len(sr)+size
    save(ip,dict(written_utc=stamp,kind='retained-representative-landscape-review',files=entries+[se],inventory_bytes=size,new_payload_bytes=total,inventoried_path_count=len(entries)+2,active_owners_uncharged=[]))
    actual=ip.stat().st_size
    if actual==size and total==charge:break
    size=actual;charge=sum(row['bytes'] for row in entries)+len(sr)+actual
else:raise AssertionError('Inventory did not stabilize')
publish(sp,sr);assert charge<250000000
j['owners'].extend(owners);j['new_owned_seconds']+=owned;j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds'];j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged'];fp['charged_seconds_this_cycle']+=owned;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+owned,2);cl['owned_seconds_remaining']=remaining;al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+owned,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-owned,2)
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
cl['comparison_layouts_used_cumulative']+=2;cl['comparison_layouts_remaining']-=2;j['new_layouts']+=2
cl['layout_note']+=' | 12 Nov representative landscapes: two completed context layouts. First job saved NZ/Uruguay, then failed on Spanish text width; retry rendered only the unsaved Spanish page. No replacement layout.'
j['qualification_round_20261110']['next']='Qualify landscape core, natural neighbors, modifications, uncertainty and missing support separately; review actual geographic variety across district banks. Source area does not cap generation. No new fitting-mask confirmation is requested for these context views.'
j['reference_landscape_checkpoint_20261112']=dict(record=str(record),summary=str(sp),inventory=str(ip),plates=plates,new_qualified_examples=0,new_source_admission=False)
j['status']='REPRESENTATIVE_LANDSCAPE_CONTEXT_REVIEWED';fp['status']=j['status'];j['written_utc']=stamp
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes'];save(lp,j)
ret['new_payload_bytes_since_audit']+=charge;ret['current_free_disk_bytes']=free;ret['written_utc']=stamp;ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp));assert ret['new_payload_bytes_since_audit']<50000000000;save(rp,ret)
print(json.dumps(summary,indent=2))
