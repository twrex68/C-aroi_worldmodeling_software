"""Close gs13 through the existing gc13 accounting/inventory transaction.

Administrative metadata only. No approval is credited, no source mask is
changed, and the complete local pass is bound to pre/post source identities.
"""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil
D=Path(__file__).resolve().parent;R=D.parents[3];O=D/'checkpoint'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,raw):
    tmp=p.with_name(p.name+'.gsclose.tmp')
    with tmp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(tmp,p)
def save(p,v):
    old=p.read_bytes() if p.exists() else b'';raw=(json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode()
    if b'\r\n' in old:raw=raw.replace(b'\n',b'\r\n')
    write(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+raw)
ctl=read(D/'CONTROL.json');lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json';rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before=[sha(lp),sha(rp)];assert before==[ctl['ledger_before_sha256'],ctl['retention_before_sha256']] and not O.exists()
j,ret=read(lp),read(rp);fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==984 and cl['owned_seconds_remaining']==438.76 and cl['new_output_bytes_remaining']==3656508911
assert cl['comparison_layouts_used_cumulative']==192 and cl['comparison_layouts_remaining']==0 and j['candidate_attempts_used']==15
attp=R/'ChatGPT/world_model/attestations/20261113_gs13_local.json';att=read(attp)
assert att['passed'] and att['tests_run']==395 and att['skips']==[] and att['full_suite_rerun']
for f in att['files']:assert sha(R/f['path'])==f['sha256'],f['path']
for f in read(D/'TEST_INPUTS_BEFORE.json')['files']:assert sha(R/f['path'])==f['sha256'],f['path']
ver=read(D/'verify_r1/out/VERIFY.json');assert ver['passed']
assert read(D/'decisions_r1/out/REPORT.json')['qualified_area_km2']==0
assert sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')==ctl['production_manifest_sha256']
owners=[]
for p in sorted(D.glob('*_owner.result.json')):
    v=read(p);assert v['accounting']['active_processes']==0 and v['state']=='WORKER_EXITED' and v['exit_code']==0
    assert not any(x.get('result')==str(p) for x in j['owners'])
    owners.append(dict(result=str(p),seconds=v['elapsed_seconds'],state=v['state'],exit_code=v['exit_code'],active_processes=0,
        peak_memory_bytes=v['accounting']['reported_peak_job_memory_bytes'],source='codex_guadix_canterbury_screening'))
assert len(owners)==len(ctl['jobs'])==9 and ctl['unowned_failed_launch_seconds']==0
spent=sum(x['seconds'] for x in owners);assert spent<ctl['reservation_owned_seconds']
remaining=round(cl['owned_seconds_remaining']-spent,2);stamp=datetime.now(timezone.utc).isoformat()
wall=(datetime.fromisoformat(stamp)-datetime.fromisoformat(ctl['written_utc'])).total_seconds()
for job in ctl['jobs']:
    v=read(D/(job['id']+'_owner.result.json'));assert sha(R/job['worker'])==job['sha256'];job.update(status=v['state'],elapsed_seconds=v['elapsed_seconds'])
status='SOURCE_SCREENING_VERIFIED_QUALIFICATION_OPEN'
ctl.update(status=status,closed_utc=stamp,owned_seconds_charged=spent,owned_seconds_remaining=remaining,new_layouts=0,new_terrain_attempts=0,tests_passed=395,tests_skipped=0,retained_failed_owners=0,request_failures=5,source_admissions=0)
save(D/'CONTROL.json',ctl)
next_work=('Adjudicate retained Guadix tree/filtering uncertainty and fan-surface works; bind Canterbury component232 to regional structural evidence and exact core/works exclusions. '
    'Do not admit the 1245.2875 km2 sensitivity bound, reject all D11 because of missing broad windows, or acquire elevation before a final measured shortfall. '
    'Next 430-second pass requests +200 seconds and 50 MB from existing storage; no layout or terrain attempt. The increase is pending, not credited.')
assert remaining<430 and remaining+200>=430
plan=dict(status='PROPOSED_NOT_APPROVED',purpose='Finish local core/works/source-use decisions on retained Guadix and the stronger Canterbury structural lead.',
    starting_owned_seconds=remaining,requested_additional_owned_seconds=200,available_if_approved_seconds=remaining+200,round_wall_reservation_seconds=430,
    output_reservation_bytes_from_existing_balance=50000000,new_output_allowance_requested_bytes=0,new_layouts_requested=0,new_terrain_attempts_requested=0,
    aggregate_cpu_count=4,memory_limit_bytes=4294967296,minimum_free_C_bytes=68719476736,mandatory_full_test_cap_seconds=300,
    stages=[dict(id='guadix_local_works_and_ground_model',seconds=70,task='Use the complete 10 m imagery and native classification crops to distinguish visible works, tree-only uncertainty and natural fan sectors. Prefer retained data; bound any finer ancillary request to the same frame. Keep local dates/error unknown where not evidenced.'),
        dict(id='canterbury_structural_core',seconds=30,task='Use component232 detailed imagery, retained folds/faults/geology and bounded primary regional evidence to test older structural-spur front/hinterland identity and measurement-relevant works. Keep component277 mixed scree/glacial context separate.'),
        dict(id='independent_readback',seconds=30,task='Independently check any final role/exclusion decisions, all saved arrays and sample-area consequences. Decide qualification or explicit deferral without relaxing quality.'),
        dict(id='complete_local_suite',seconds=300,task='Required local publication gate with dependency preflight, retained report and attestation; no GitHub jobs.')],
    frozen_inputs=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p)) for p in [D/'binding_r1/out/REPORT.json',D/'decisions_r1/out/REPORT.json',D/'verify_r1/out/VERIFY.json',D/'INSPECTION.json']],
    limits=['No new elevation, terrain attempt or styled layout.','No blanket vegetation release or invented accuracy/error weights.','Standing content acceptance applies only if the articulated qualification gates are actually met.','Full LP remains held; these two examples cannot alone complete the other missing class banks.'])
save(D/'NEXT_ROUND_PLAN.json',plan)
record=R/'ChatGPT/world_model/GUADIX_CANTERBURY_SCREENING_2026-11-13.md'
pointer=('**13 November - Guadix source lineage and complete imagery screened; Canterbury structural details verified.** '
    'Official metadata identifies a LiDAR ground model and CC-BY4.0; a conflicting WCS radiance-unit field remains explicit. All 15,210,000 Guadix image pixels and 608,400 screening cells verify. '
    'Strict partial screening leaves 699.6675 km2 context, 23.0575 km2 fan candidates and 68.035 km2 separate glacis; two fan 1 km opportunities remain unqualified. '
    'Tree-only uncertainty accounts for 545.62 km2; the 1,245.2875 km2 potential-context sensitivity is not admission or proof that more elevation is needed. '
    'Two 4 m Canterbury details verify 444,881 pixels: component232 is a grassy structural-spur lead, while277 retains substantial scree/glacial ambiguity. '
    'Nine owners closed without failure; five HTTP failures remain retained. 395 fresh local tests pass, zero skips; all 10,934 input hashes match before/after. '
    f'{remaining:.2f} owned seconds remain. No new source admission, elevation, terrain or styled layout; manifestv6 and full LP hold unchanged. '
    'Layouts192/allowance152 retain historical40 overrun; attempts15/15. Next 430-second local qualification pass proposes +200 seconds and 50 MB existing storage, no terrain/layout; that increase is pending and uncredited. '
    'Record: ChatGPT/world_model/GUADIX_CANTERBURY_SCREENING_2026-11-13.md. Plan: ChatGPT/world_model/evidence/gs13/NEXT_ROUND_PLAN.json.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n';write(p,bom+pointer.encode()+nl*2+raw[len(bom):])
O.mkdir()
for i,p in enumerate((lp,rp)):shutil.copy2(p,O/f'before_{i}_{p.name}')
summary=dict(written_utc=stamp,owners_reconciled=9,retained_failed_owners=0,request_failures=5,wall_seconds_since_reservation=wall,owned_seconds_charged=spent,
    unowned_failed_launch_seconds=0,remaining_seconds=remaining,tests=395,skips=0,local_attestation=attp.relative_to(R).as_posix(),local_attestation_sha256=sha(attp),
    guadix_strict_context_km2=699.6675,guadix_potential_context_before_tree_hold_km2=1245.2875,guadix_fan_candidate_km2=23.0575,guadix_registered_fan_1km_windows=2,
    guadix_image_pixels_verified=15210000,canterbury_detail_pixels_verified=444881,source_admissions=0,newly_qualified_banks=0,new_layouts=0,new_terrain_attempts=0,
    production_manifest_unchanged=True,full_lp_plate_held=True,next=next_work)
base=record.read_bytes().split(b'\nWall-clock: pending')[0]
paths={p for p in D.rglob('*') if p.is_file()}|{record,attp,R/'ChatGPT/world_model/attestations/README.md'}|{R/x for x in docs}
entries=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(paths)]
round_files=sum(p.is_file() for p in D.rglob('*'))+2;ip,sp=O/'RETENTION.json',O/'CHECKPOINT.json';charge=size=0;capacity=cl['new_output_bytes_remaining']
for _ in range(16):
    tail=(f'\n## Closed local validation and resources\n\nAll nine owners are closed successfully. The fresh complete local run passes 395 tests, zero skips. '
        'The [attestation](attestations/20261113_gs13_local.json) verifies all 10,934 recorded inputs before and after the run. No hosted CI is used. '
        f'**{remaining:.2f} owned seconds and {capacity-charge:,} output bytes remain.** The [next prepared pass](evidence/gs13/NEXT_ROUND_PLAN.json) requests **200 additional seconds**, 50 MB from existing storage, no layout and no terrain attempt. '
        'This new increase is pending and has not been credited. The 300-second local-test reservation leaves insufficient time for that next 430-second pass.\n\n'
        f'Wall-clock since reservation: {wall:.3f} seconds through this checkpoint.\n'
        f'Compute and disk consumed: {spent:.9f} owned seconds; {charge:,} conservatively inventoried bytes; no pre-owner charge.\n'
        f'Files added: {round_files} retained round files plus work record and attestation; shared metadata edits are inventoried.\n'
        'Product value: completed source/imagery custody and identified specific natural-core and works uncertainties before they bias the 50 m terrain carvers.\n')
    write(record,base+tail.encode());row=next(v for v in entries if v['path']==record.relative_to(R).as_posix());row.update(bytes=record.stat().st_size,sha256=sha(record))
    summary.update(new_payload_bytes=charge,remaining_output_bytes=capacity-charge);raw=(json.dumps(summary,indent=2)+'\n').encode();total=sum(v['bytes'] for v in entries)+len(raw)+size
    save(ip,dict(written_utc=stamp,files=entries+[dict(path=sp.relative_to(R).as_posix(),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())],inventory_bytes=size,new_payload_bytes=total,active_owners_uncharged=[]))
    actual=ip.stat().st_size
    if actual==size and total==charge:break
    size=actual;charge=sum(v['bytes'] for v in entries)+len(raw)+actual
else:raise AssertionError('Inventory did not stabilize')
write(sp,raw);assert 0<charge<ctl['reservation_output_bytes'] and charge<capacity
j['owners'].extend(owners);j['new_owned_seconds']+=spent;j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds'];j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp['charged_seconds_this_cycle']+=spent;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining'];cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+spent,2);cl['owned_seconds_remaining']=remaining
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+spent,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-spent,2)
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['guadix_canterbury_screening_20261113']=dict(record=str(record),checkpoint=str(sp),inventory=str(ip),attestation=str(attp),next=next_work)
j['qualification_round_20261110']['next']=next_work;j['status']=fp['status']=status;j['written_utc']=stamp
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes'] and ret['new_payload_bytes_since_audit']+charge<50000000000
assert [sha(lp),sha(rp)]==before;save(lp,j)
ret.update(new_payload_bytes_since_audit=ret['new_payload_bytes_since_audit']+charge,current_free_disk_bytes=free,written_utc=stamp)
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp));save(rp,ret)
print(json.dumps(summary,indent=2))
