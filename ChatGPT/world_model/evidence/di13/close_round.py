"""Close the bounded imagery pass; retain failures and charge advisory separately."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, os, shutil
D=Path(__file__).resolve().parent; R=D.parents[3]; O=D/'checkpoint'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p, raw):
    temp=p.with_name(p.name+'.diclose.tmp')
    with temp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(temp,p)
def save(p,v):
    old=p.read_bytes() if p.exists() else b''
    raw=(json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode()
    if b'\r\n' in old:raw=raw.replace(b'\n',b'\r\n')
    write(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+raw)
ctl=read(D/'CONTROL.json')
lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json'
rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before=[sha(lp),sha(rp)]
assert before==[ctl['ledger_before_sha256'],ctl['retention_before_sha256']] and not O.exists()
j,ret=read(lp),read(rp);fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==1029 and cl['owned_seconds_remaining']==353.93 and cl['new_output_bytes_remaining']==3247332257
assert cl['comparison_layouts_used_cumulative']==192 and cl['comparison_layouts_remaining']==1
assert al['comparison_layouts_cumulative_ceiling']==153 and j['candidate_attempts_used']==15
assert ctl['layout_permit']['state']=='saved' and sha(R/ctl['layout_permit']['output'])==ctl['layout_permit']['sha256']
inspection=read(D/'LAYOUT_INSPECTION.json');assert inspection['passed_for_source_progress_review'] and inspection['new_renders']==0
attp=R/'ChatGPT/world_model/attestations/20261113_di13_local.json';att=read(attp)
assert att['passed'] and att['tests_run']==395 and att['skips']==[] and att['full_suite_rerun']
for f in att['files']:assert sha(R/f['path'])==f['sha256'],f['path']
for f in read(D/'TEST_INPUTS_BEFORE.json')['files']:assert sha(R/f['path'])==f['sha256'],f['path']
ver=read(D/'verify_r1/out/VERIFY.json');assert ver['passed'];review=read(D/'SCIENTIFIC_REVIEW.json')
for f in review['files']:assert sha(R/f['path'])==f['sha256'],f['path']
assert sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')==ctl['production_manifest_sha256']
assert ret['new_payload_bytes_since_audit']==0
owners=[]
for p in sorted(D.glob('*_owner.result.json')):
    v=read(p);assert v['accounting']['active_processes']==0
    assert not any(x.get('result')==str(p) for x in j['owners'])
    owners.append(dict(result=str(p),seconds=v['elapsed_seconds'],state=v['state'],exit_code=v['exit_code'],
        active_processes=0,peak_memory_bytes=v['accounting']['reported_peak_job_memory_bytes'],source='codex_death_valley_imagery_recovery'))
assert len(owners)==len(ctl['jobs'])==9 and sum(x['exit_code']!=0 for x in owners)==1 and ctl['unowned_failed_launch_seconds']==0
failed_requests=sum(x['status']=='FAILED' for x in read(D/'recover_r1/out/REPORT.json')['requests']);assert failed_requests==2
owned=sum(x['seconds'] for x in owners);advisory=read(D/'ADVISORY.json')['charged_seconds'];assert advisory==9.6
spent=owned+advisory;assert spent<ctl['reservation_owned_seconds']
remaining=round(ctl['starting_owned_seconds']-spent,2)
stamp=datetime.now(timezone.utc).isoformat();wall=(datetime.fromisoformat(stamp)-datetime.fromisoformat(ctl['written_utc'])).total_seconds()
for job in ctl['jobs']:
    v=read(D/(job['id']+'_owner.result.json'));assert sha(R/job['worker'])==job['sha256']
    job.update(status=v['state'],elapsed_seconds=v['elapsed_seconds'])
status='DEATH_VALLEY_IMAGERY_VERIFIED_PARTIAL_REVIEW_COMPLETE_SOURCE_QUALIFICATION_OPEN'
ctl.update(status=status,closed_utc=stamp,owned_seconds_charged=owned,advisory_seconds_charged=advisory,
    total_processing_seconds_charged=spent,owned_seconds_remaining=remaining,new_layouts=1,new_terrain_attempts=0,
    tests_passed=395,tests_skipped=0,retained_failed_owners=1,request_failures=2,source_admissions=0)
save(D/'CONTROL.json',ctl)
next_work=('Qualify independently mapped Death Valley fan sectors, active channels and measurement-relevant works using retained imagery before source-use admission. '
 'No new elevation or repeat roster approval is indicated. Separately diagnose the retained inland drainage failure before any new terrain attempt. '
 'Full LP remains held for eleven bank qualifications and plate software proofs. No additional allowance is requested or credited by this close.')
record=R/'ChatGPT/world_model/DEATH_VALLEY_IMAGERY_RECOVERY_2026-11-13.md'
base=record.read_bytes().split(b'\nWall-clock: pending')[0]
assert hashlib.sha256(base).hexdigest()==review['scientific_record_prefix_sha256']
pointer=('**13 November - Death Valley imagery recovered and approved review inspected; qualification remains open.** '
 'All 80 dated image identities join across USGS and the official CDFW mirror of USDA NAIP 2022; 18,653,889 raw pixels and all one million registered cells independently verify. '
 'Complete-image support excludes 1,002 edge cells (2.505 km2). Known partial quality/toe/road/image holds union to 129.135 km2; '
 'remaining 2,370.865 km2 landscape/context and 123.620 km2 mapped alluvial interior are unqualified. Seven registered 1 km windows and zero 4 km windows remain; no new core-size minimum is imposed. '
 'Eight visual profile leads are not qualified measurements. Exact sectors, active channels, complete works and temporal/source-use uncertainty remain open. '
 'One approved R117 review is saved and inspected, with no replacement. Nine owners closed, including one retained registration failure; two USGS image timeouts retained. '
 f'395 fresh local tests pass, zero skips; unchanged 10,934 inputs bind the later evidence-only work. {remaining:.2f} owned seconds remain after a separate 9.6-second read-only advisory charge. '
 'No new admission, bank, terrain or production release. Layouts193/allowance153 preserve historical40 overrun; zero available. Attempts15/15 and manifestv6 unchanged. '
 'Progress review separates the eleven unqualified banks from the failed real inland drainage and remaining plate software. No additional allowance requested. '
 'Record: ChatGPT/world_model/DEATH_VALLEY_IMAGERY_RECOVERY_2026-11-13.md.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b''
    nl=b'\r\n' if b'\r\n' in raw else b'\n';write(p,bom+pointer.encode()+nl*2+raw[len(bom):])
O.mkdir()
for i,p in enumerate((lp,rp)):shutil.copy2(p,O/f'before_{i}_{p.name}')
summary=dict(written_utc=stamp,owners_reconciled=9,retained_failed_owners=1,request_failures=2,
    wall_seconds_since_reservation=wall,owned_seconds_charged=owned,advisory_seconds_charged=advisory,
    total_processing_seconds_charged=spent,unowned_failed_launch_seconds=0,remaining_seconds=remaining,
    tests=395,skips=0,local_attestation=attp.relative_to(R).as_posix(),local_attestation_sha256=sha(attp),
    imagery_pixels_verified=18653889,registered_study_cells_verified=1000000,source_admissions=0,newly_qualified_banks=0,
    new_layouts=1,layouts_available=0,new_terrain_attempts=0,production_manifest_unchanged=True,full_lp_plate_held=True,
    prior_retention_audit_preserved=True,reclaimed_bytes=0,next=next_work)
paths={p for p in D.rglob('*') if p.is_file()}|{record,attp,R/'README.md',R/'ChatGPT/world_model/attestations/README.md'}|{R/x for x in docs}
entries=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(paths)]
round_files=sum(p.is_file() for p in D.rglob('*'))+2
ip,sp=O/'RETENTION.json',O/'CHECKPOINT.json';charge=size=0;capacity=cl['new_output_bytes_remaining']
for _ in range(16):
    tail=(f'\n## Closed local validation and resources\n\nAll nine owned jobs are closed, including the retained registration failure. Two provider image timeouts remain recorded. '
        'The fresh complete Windows run passes **395 tests, zero skips**. '
        'The [attestation](attestations/20261113_di13_local.json) binds all 10,934 pre-run inputs, still identical after the later evidence-only work. '
        'The new evidence workers have separate full-population, geometry, mask and image checks; the contract suite does not test those workers. No hosted CI is used. '
        f'**{remaining:.2f} owned seconds and {capacity-charge:,} output bytes remain.** The approved review is consumed; no terrain attempt was used. '
        'Layouts are 193 against allowance153 with the historical40 overrun retained, leaving zero newly available. Attempts remain15/15. '
        'No additional allowance is requested. The prior completed 50 GB retention audit is preserved; this pass starts the next accumulation interval without deleting or moving files.\n\n'
        f'Wall-clock since reservation: {wall:.3f} seconds through this checkpoint.\n'
        f'Compute and disk consumed: {owned:.9f} owned seconds plus 9.6 seconds of separately charged read-only advisory tool time; {charge:,} conservatively inventoried bytes. '
        'Advisory time is not represented as an owned-process measurement or failed launch.\n'
        f'Files added: {round_files} retained round files plus work record and attestation; shared metadata edits are inventoried.\n'
        'Product value: missing imagery recovered, exact observed partial holds verified and one contextual review inspected; source admission and the full LP software/science gates remain open.\n')
    write(record,base+tail.encode())
    row=next(v for v in entries if v['path']==record.relative_to(R).as_posix());row.update(bytes=record.stat().st_size,sha256=sha(record))
    summary.update(new_payload_bytes=charge,remaining_output_bytes=capacity-charge)
    raw=(json.dumps(summary,indent=2)+'\n').encode();total=sum(v['bytes'] for v in entries)+len(raw)+size
    save(ip,dict(written_utc=stamp,files=entries+[dict(path=sp.relative_to(R).as_posix(),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())],
        inventory_bytes=size,new_payload_bytes=total,active_owners_uncharged=[]))
    actual=ip.stat().st_size
    if actual==size and total==charge:break
    size=actual;charge=sum(v['bytes'] for v in entries)+len(raw)+actual
else:raise AssertionError('Inventory did not stabilize')
write(sp,raw);assert 0<charge<ctl['reservation_output_bytes'] and charge<capacity
network=sum(p.stat().st_size for p in D.rglob('response.bin'));assert network<=ctl['network_bytes_cap']
j['owners'].extend(owners);j['new_owned_seconds']+=owned
j['non_owner_advisory_seconds_charged']=j.get('non_owner_advisory_seconds_charged',0)+advisory
j.setdefault('non_owner_advisory_records',[]).append(dict(path=str(D/'ADVISORY.json'),sha256=sha(D/'ADVISORY.json'),seconds=advisory))
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds']+j['non_owner_advisory_seconds_charged']
j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
j['execution_charge_formula']='new_owned_seconds + unowned_failed_launch_seconds + non_owner_advisory_seconds_charged; current available allowance is close_20261109.owned_seconds_remaining'
fp['charged_seconds_this_cycle']+=spent;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+spent,2);cl['owned_seconds_remaining']=remaining
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+spent,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-spent,2)
cl['comparison_layouts_used_cumulative']=193;cl['comparison_layouts_remaining']=0
cl['layout_note']+=' | di13 saved and inspected one authorized Death Valley partial-qualification review: 193 used, allowance153, historical40 overrun unchanged, zero newly available.'
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge
cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['death_valley_imagery_recovery_20261113']=dict(record=str(record),checkpoint=str(sp),inventory=str(ip),attestation=str(attp),next=next_work)
j['qualification_round_20261110']['next']=next_work;j['status']=fp['status']=status;j['written_utc']=stamp
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes']
assert [sha(lp),sha(rp)]==before;save(lp,j)
ret['new_payload_bytes_since_audit']+=charge
ret.update(current_free_disk_bytes=free,written_utc=stamp)
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,
    written_utc=stamp,included_in_audit_closing_baseline=False));save(rp,ret)
print(json.dumps(summary,indent=2))
