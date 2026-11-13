"""Close the authorized pass using the existing cn13 accounting transaction."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil
D=Path(__file__).resolve().parent;R=D.parents[3];O=D/'checkpoint'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,raw):
    tmp=p.with_name(p.name+'.gcclose.tmp')
    with tmp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(tmp,p)
def save(p,v):
    old=p.read_bytes() if p.exists() else b'';raw=(json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode()
    if b'\r\n' in old:raw=raw.replace(b'\n',b'\r\n')
    write(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+raw)
ctl=read(D/'CONTROL.json');lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json'
rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json';before=[sha(lp),sha(rp)]
assert before==[ctl['ledger_before_sha256'],ctl['retention_before_sha256']] and not O.exists()
j,ret=read(lp),read(rp);fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==974 and cl['owned_seconds_remaining']==596.45 and cl['new_output_bytes_remaining']==3698434428
assert cl['comparison_layouts_used_cumulative']==192 and cl['comparison_layouts_remaining']==0 and j['candidate_attempts_used']==15
attp=R/'ChatGPT/world_model/attestations/20261113_gc13_local.json';att=read(attp)
assert att['passed'] and att['tests_run']==395 and att['skips']==[] and att['full_suite_rerun']
for v in att['files']:assert sha(R/v['path'])==v['sha256'],v['path']
for f in read(D/'TEST_INPUTS_BEFORE.json')['files']:assert sha(R/f['path'])==f['sha256'],f['path']
for name in ('verify_r1','verify_edges_r1'):assert read(D/name/'out/VERIFY.json')['passed']
ir=read(D/'integrate_r1/out/REPORT.json');assert ir['qualified_area_km2']==0
assert sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')==ctl['production_manifest_sha256']
owners=[]
for p in sorted(D.glob('*_owner.result.json')):
    v=read(p);assert v['accounting']['active_processes']==0
    assert not any(x.get('result')==str(p) for x in j['owners'])
    owners.append(dict(result=str(p),seconds=v['elapsed_seconds'],state=v['state'],exit_code=v['exit_code'],active_processes=0,
        peak_memory_bytes=v['accounting']['reported_peak_job_memory_bytes'],source='codex_guadix_canterbury_qualification'))
assert len(owners)==len(ctl['jobs'])==10 and sum(x['exit_code']!=0 for x in owners)==2
spent=sum(x['seconds'] for x in owners);assert spent<580 and ctl['unowned_failed_launch_seconds']==0
remaining=round(cl['owned_seconds_remaining']-spent,2);stamp=datetime.now(timezone.utc).isoformat()
wall=(datetime.fromisoformat(stamp)-datetime.fromisoformat(ctl['written_utc'])).total_seconds()
for job in ctl['jobs']:
    v=read(D/(job['id']+'_owner.result.json'));assert sha(R/job['worker'])==job['sha256']
    job.update(status=v['state'],elapsed_seconds=v['elapsed_seconds'])
ctl.update(status='RETAINED_ROLE_SUPPORT_VERIFIED_QUALIFICATION_OPEN',closed_utc=stamp,owned_seconds_charged=spent,owned_seconds_remaining=remaining,
    new_layouts=0,new_terrain_attempts=0,tests_passed=395,tests_skipped=0,retained_failed_owners=2,request_failures=4,incomplete_map_responses_recovered=1,source_admissions=0)
save(D/'CONTROL.json',ctl)
record=R/'ChatGPT/world_model/GUADIX_CANTERBURY_QUALIFICATION_2026-11-13.md'
next_work=('Continue bounded Guadix mapped-fan source-use screening and a qualifying representative landscape; separate Canterbury fold sectors from volcanic/glacial roles. '
    'No repeat roster approval, broad acquisition or new terrain/layout is indicated. Reserve 300 seconds for any next complete local suite; make the next pass concrete within the remaining balance.')
pointer=('**13 November - Guadix fan leads and Canterbury structural roles verified; qualification remains open.** '
    'All 2,433,600 retained Guadix elevation cells and all 1,549 mapped polygons verify. Partial holds leave 29.895 km2 of explicitly mapped fan candidates with 25 registered complete 1 km windows; '
    '85.15 km2 of glacis stays separate. The 1,521 km2 numeric frame is not an admitted expansion of the old 900 km2 study. '
    'PNOA centre metadata is July 2022; full dated/works/uncertainty screening remains open. Seven Canterbury windows cross mapped folds; 43 touch Hinds River dacite and require separate volcanic/mixed-role assessment. '
    'All 110 windows and 868,111 raw-image pixels verify. Ten owners closed, including two retained failures; 395 fresh local tests pass, zero skips, with pre/post hashes for 10,934 input files. '
    f'{remaining:.2f} owned seconds remain. No new admission, elevation, terrain attempt or styled layout; manifestv6 and full LP hold unchanged. '
    'The +400 seconds were approved and credited once; no additional resources are requested for this completed pass. '
    'Record: ChatGPT/world_model/GUADIX_CANTERBURY_QUALIFICATION_2026-11-13.md. Attestation: ChatGPT/world_model/attestations/20261113_gc13_local.json.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    write(p,bom+pointer.encode()+nl*2+raw[len(bom):])
O.mkdir()
for i,p in enumerate((lp,rp)):shutil.copy2(p,O/f'before_{i}_{p.name}')
summary=dict(written_utc=stamp,owners_reconciled=10,retained_failed_owners=2,request_failures=4,recovered_truncated_map_responses=1,
    wall_seconds_since_reservation=wall,owned_seconds_charged=spent,unowned_failed_launch_seconds=0,remaining_seconds=remaining,
    tests=395,skips=0,local_attestation=attp.relative_to(R).as_posix(),local_attestation_sha256=sha(attp),
    guadix_complete_features=1549,guadix_fan_candidate_km2=29.895,guadix_registered_fan_1km_windows=25,
    canterbury_fold_crossing_windows=7,canterbury_dacite_crossing_windows=43,raw_image_pixels_verified=868111,
    source_admissions=0,newly_qualified_banks=0,new_layouts=0,new_terrain_attempts=0,production_manifest_unchanged=True,full_lp_plate_held=True,next=next_work)
base=record.read_bytes();paths={p for p in D.rglob('*') if p.is_file()}|{record,attp,R/'ChatGPT/world_model/attestations/README.md'}|{R/x for x in docs}
entries=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(paths)]
round_files=sum(p.is_file() for p in D.rglob('*'))+2;ip,sp=O/'RETENTION.json',O/'CHECKPOINT.json';charge=size=0;capacity=cl['new_output_bytes_remaining']
for _ in range(16):
    tail=(f'\n## Closed local validation and resources\n\nAll ten owners are closed, including two retained failures. The fresh complete local run passes 395 tests with zero skips. '
        'The [attestation](attestations/20261113_gc13_local.json) verifies all 10,934 recorded input identities before and after the run. '
        'No hosted CI run is used. Source-analysis workers have the separate independent readbacks above. '
        f'**{remaining:.2f} owned seconds and {capacity-charge:,} output bytes remain.** No additional resources are requested for this completed pass.\n\n'
        f'Wall-clock since reservation: {wall:.3f} seconds through this checkpoint.\n'
        f'Compute and disk consumed: {spent:.9f} owned seconds; {charge:,} conservatively inventoried bytes; no pre-owner charge.\n'
        f'Files added: {round_files} retained round files plus work record and attestation; shared metadata edits are inventoried.\n'
        'Product value: identified usable fan-measurement opportunities and separated incompatible structural/volcanic roles before they can bias the 50 m terrain carvers.\n')
    write(record,base+tail.encode());row=next(v for v in entries if v['path']==record.relative_to(R).as_posix());row.update(bytes=record.stat().st_size,sha256=sha(record))
    summary.update(new_payload_bytes=charge,remaining_output_bytes=capacity-charge);raw=(json.dumps(summary,indent=2)+'\n').encode()
    total=sum(v['bytes'] for v in entries)+len(raw)+size
    save(ip,dict(written_utc=stamp,files=entries+[dict(path=sp.relative_to(R).as_posix(),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())],inventory_bytes=size,new_payload_bytes=total,active_owners_uncharged=[]))
    actual=ip.stat().st_size
    if actual==size and total==charge:break
    size=actual;charge=sum(v['bytes'] for v in entries)+len(raw)+actual
else:raise AssertionError('Inventory did not stabilize')
write(sp,raw);assert 0<charge<ctl['reservation_output_bytes'] and charge<capacity
j['owners'].extend(owners);j['new_owned_seconds']+=spent
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds'];j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp['charged_seconds_this_cycle']+=spent;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+spent,2);cl['owned_seconds_remaining']=remaining
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+spent,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-spent,2)
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['guadix_canterbury_qualification_20261113']=dict(record=str(record),checkpoint=str(sp),inventory=str(ip),attestation=str(attp),next=next_work)
j['qualification_round_20261110']['next']=next_work;j['status']=fp['status']='RETAINED_ROLE_SUPPORT_VERIFIED_QUALIFICATION_OPEN';j['written_utc']=stamp
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes'] and ret['new_payload_bytes_since_audit']+charge<50000000000
assert [sha(lp),sha(rp)]==before;save(lp,j)
ret.update(new_payload_bytes_since_audit=ret['new_payload_bytes_since_audit']+charge,current_free_disk_bytes=free,written_utc=stamp)
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp));save(rp,ret)
print(json.dumps(summary,indent=2))
