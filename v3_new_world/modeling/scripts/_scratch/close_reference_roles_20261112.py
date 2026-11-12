"""Close exact role-review receipts; reuse prior fixed-point payload accounting.
No terrain computation, new source admission, or authority is created here.
"""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, os, shutil

R=Path(__file__).resolve().parents[4]
E=R/'ChatGPT/world_model/evidence';B=E/'LP_R04_20261025'
S=R/'v3_new_world/modeling/scripts/_scratch'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def publish(p,raw):
    temp=p.with_name(p.name+'.role-close.tmp')
    with temp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(temp,p)
def save(p,obj):
    old=p.read_bytes() if p.exists() else b''
    s=json.dumps(obj,indent=2,ensure_ascii=False)+'\n'
    if b'\r\n' in old:s=s.replace('\n','\r\n')
    publish(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+s.encode())

lp=B/'repair25_approved_cycle_20261101.json'
rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j,ret=read(lp),read(rp)
fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==750
assert cl['owned_seconds_remaining']==3844.06 and cl['new_output_bytes_remaining']==5501356582
assert cl['comparison_layouts_remaining']==2
names=['reference_role_metadata_20261112','southland_role_imagery_20261112',
 'southland_role_imagery_r2_20261112','reference_role_packages_20261112',
 'reference_role_verify_20261112','reference_role_verify_r2_20261112',
 'southland_direct_registration_20261112','reference_role_plates_20261112','reference_role_tests_20261112']
files=set();owners=[]
for name in names:
    p=E/(name+'_owner.result.json');result=read(p)
    assert result['state'] in ('WORKER_EXITED','WORKER_FAILURE') and result['accounting']['active_processes']==0
    assert not any(row['result']==str(p) for row in j['owners'])
    assert result['exit_code']==(1 if name=='reference_role_verify_20261112' else 0)
    owners.append(dict(result=str(p),seconds=result['elapsed_seconds'],state=result['state'],active_processes=0,
        peak_memory_bytes=result['accounting']['reported_peak_job_memory_bytes']))
    start=read(E/(name+'_owner.start.json'));parent=Path(start['work']).parent
    assert parent.is_relative_to(B)
    files.update(parent.rglob('*'));files.update(E.glob(name+'_owner.*'))
tests=read(B/'rt12/out/TESTS.json')
assert tests['passed'] and tests['tests_run']==318 and not tests['skipped']
for row in tests['test_sources']:assert sha(R/'ChatGPT/world_model'/row['path'])==row['sha256']
assert read(B/'rv12r2/out/REPORT.json')['passed'] and read(B/'rd12/out/REPORT.json')['passed']
pr=read(B/'rp12/out/REPORT.json');assert pr['layouts']==2
plates=pr['plates'];assert len(plates)==2
for plate in plates:
    assert sha(R/plate['path'])==plate['sha256']
    for item in plate['inputs']:assert sha(R/item['path'])==item['sha256']
owned=sum(row['seconds'] for row in owners);remaining=round(3844.06-owned,2)
integration=read(B/'reference_landscape_checkpoint_20261112/CHECKPOINT.json')['staged_integration_seconds_remaining']-owners[-1]['seconds']
assert integration>=0
assert sum(x['seconds'] for x in owners[:3])<200
assert owners[3]['seconds']+owners[6]['seconds']<120
assert owners[4]['seconds']+owners[5]['seconds']<60 and owners[7]['seconds']<60
O=B/'reference_role_checkpoint_20261112';O.mkdir();stamp=datetime.now(timezone.utc).isoformat()
for index,p in enumerate((lp,rp)):shutil.copy2(p,O/f'before_{index}_{p.name}')
record=R/'ChatGPT/world_model/REFERENCE_ROLE_QUALIFICATION_2026-11-12.md'
pointer=('**12 November - representative terrain roles and dated imagery reviewed.** Retained Spanish context now has 1,402 km2 observed per landscape. After quality holds, Cordoba has a provisional 1,208.136875 km2 candidate and Guadalete 912.564375 km2, below the 1,000 km2 sample minimum. Core morphology and neighboring context remain separate; neither sample is newly qualified. Southland has complete January-April 2023 imagery for its existing 2,500 km2 frame, with all 4,000,000 registered pixels independently checked. No terrain heights or historical masks changed. '
 f'All nine owners closed, including the retained verifier failure and rejected image export; {remaining:.2f} owned seconds remain. Full local suite: 318 tests, zero skips. Two inspected layouts charged, 120/120, zero remain; attempts 7/14. '
 'Record, review plates and concrete proposal for two further layouts: ChatGPT/world_model/REFERENCE_ROLE_QUALIFICATION_2026-11-12.md. Proposed next checks and a 140-second test allocation use existing total compute/storage, subject to the stated allocation decision; no additional time/storage is requested. Source admission, fitting and generation remain unreleased.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b''
    nl=b'\r\n' if b'\r\n' in raw else b'\n'
    publish(p,bom+pointer.encode()+nl*2+raw[len(bom):])
base=record.read_bytes()+('\n## Verification and resource closure\n\n'+pointer+'\n\nGit retains the recipes, small reports, hashes and failure receipts. Large terrain, image and review files remain local with exact identities in the reports. Software CI and exact readback do not constitute source or terrain acceptance.\n').encode()
publish(record,base)
(O/'PR_BODY.md').write_text('Separates provisional district morphology, neighboring terrain and quality holds in retained reference landscapes. Both Spanish packages recover 1,402 km2 of unchanged source terrain; candidate landscape area after holds is 1,208.136875 km2 for Cordoba and 912.564375 km2 for Guadalete. Neither is newly qualified.\n\nAdds dated 2023 council imagery for the existing 2,500 km2 Southland frame and independently verifies every registered pixel. Two inspected layouts expose roles, missing data and quality limitations. Historical masks and elevation arrays remain unchanged. Rejected exports, partial transfers, verifier failure and superseded registration are retained and charged.\n\nValidation: exact all-cell Spanish source preservation, independent quality-mask construction, direct all-pixel Southland registration checks, and 318 local tests with zero skips. Nine owned jobs closed. Current layout allowance is exhausted; the record proposes two further reviews within existing total compute/storage.\n\nGenerated with Codex.\n',encoding='utf-8')
files.update(R/p for p in docs+['README.md']);files.add(record)
files.update(S/(n+'.py') for n in names[:-1] if (S/(n+'.py')).exists())
# The r2 verifier source uses the suffix after the date.
files.add(S/'verify_reference_roles_20261112.py');files.add(S/'verify_reference_roles_20261112_r2.py')
files.add(S/'southland_role_imagery_20261112_r2.py')
files.add(Path(__file__));files.update(O.rglob('*'))
entries=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files) if p.is_file()]
ip=O/'RETENTION.json';sp=O/'CHECKPOINT.json';size=charge=0
summary=dict(written_utc=stamp,owners_charged=9,owned_seconds=owned,remaining_seconds=remaining,
 staged_integration_seconds_remaining=integration,tests=318,skips=0,newly_qualified_examples=0,
 newly_qualified_banks=0,new_admission_km2=0,layouts_used=2,layouts_remaining=0,
 terrain_attempts_used=0,new_elevation_downloads=0,dated_southland_imagery_km2=2500,
 spanish_observed_per_sample_km2=1402,candidate_landscape_km2={'cordoba':1208.136875,'guadalete':912.564375},
 plates=plates,next_layout_proposal=2,next_proposal_approved=False)
for _ in range(16):
    tail=f'\nWall-clock spent: see nine owned start/result receipts; editing, visual inspection and Git/CI are separate.\nCompute and disk consumed: {owned:.6f} owned seconds; {charge:,} new bytes. Remaining: {remaining:.2f} seconds and {5501356582-charge:,} bytes. Staged integration reservation remaining: {integration:.6f} seconds.\nFiles added/accounted: {len(entries)+2} paths or versions; two layouts, zero terrain attempts.\nProduct value: source-preserving role/context packages, modern Southland imagery, independent verification and explicit qualification gaps.\n'
    publish(record,base+tail.encode());entry=next(row for row in entries if row['path']==str(record))
    entry.update(bytes=record.stat().st_size,sha256=sha(record))
    summary.update(new_bytes=charge,remaining_bytes=5501356582-charge)
    sr=(json.dumps(summary,indent=2)+'\n').encode();se=dict(path=str(sp),bytes=len(sr),sha256=hashlib.sha256(sr).hexdigest())
    total=sum(row['bytes'] for row in entries)+len(sr)+size
    save(ip,dict(written_utc=stamp,kind='representative-role-and-dated-imagery-review',files=entries+[se],
        inventory_bytes=size,new_payload_bytes=total,inventoried_path_count=len(entries)+2,active_owners_uncharged=[]))
    actual=ip.stat().st_size
    if actual==size and total==charge:break
    size=actual;charge=sum(row['bytes'] for row in entries)+len(sr)+actual
else:raise AssertionError('Inventory did not stabilize')
publish(sp,sr);assert charge<400000000
j['owners'].extend(owners);j['new_owned_seconds']+=owned
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds']
j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp['charged_seconds_this_cycle']+=owned;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+owned,2)
cl['owned_seconds_remaining']=remaining;al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+owned,2)
al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-owned,2)
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip))
cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
cl['comparison_layouts_used_cumulative']+=2;cl['comparison_layouts_remaining']-=2;j['new_layouts']+=2
cl['layout_note']+=' | 12 Nov role qualification: two completed and inspected layouts, Spanish roles and Southland 2023. No replacement layout. Zero remain.'
j['qualification_round_20261110']['next']='Qualify source roles, works and uncertainty within retained frames; measure regional independence. Two further layouts and reallocation of the test reservation are proposed, not approved. No new qualified example or terrain generation.'
j['reference_role_checkpoint_20261112']=dict(record=str(record),summary=str(sp),inventory=str(ip),plates=plates,new_qualified_examples=0,new_source_admission=False)
j['status']='REPRESENTATIVE_ROLES_AND_DATED_IMAGERY_REVIEWED';fp['status']=j['status'];j['written_utc']=stamp
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes'];save(lp,j)
ret['new_payload_bytes_since_audit']+=charge;ret['current_free_disk_bytes']=free;ret['written_utc']=stamp
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp))
assert ret['new_payload_bytes_since_audit']<50000000000;save(rp,ret)
print(json.dumps({k:v for k,v in summary.items() if k!='plates'},indent=2))
