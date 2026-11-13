"""Close cf13 once using the cq13 ledger/inventory transaction convention.

Reuse check: cq13/close_round.py supplies compare-and-swap, retained failures,
root pointers and stable payload inventory. No new resource accounting system.
All source analysis is complete before this administrative reconciliation.
"""
from datetime import datetime,timezone
from pathlib import Path
import hashlib,json,os,shutil
D=Path(__file__).resolve().parent;R=D.parents[3];O=D/'checkpoint'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,raw):
    tmp=p.with_name(p.name+'.cf13.tmp')
    with tmp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(tmp,p)
def save(p,v):
    old=p.read_bytes() if p.exists() else b'';raw=(json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode()
    if b'\r\n' in old:raw=raw.replace(b'\n',b'\r\n')
    write(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+raw)
ctl=read(D/'CONTROL.json');lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json'
rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json';before=[sha(lp),sha(rp)]
assert before==[ctl['ledger_before_sha256'],ctl['retention_before_sha256']]
j,ret=read(lp),read(rp);fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==952 and cl['owned_seconds_remaining']==559 and cl['new_output_bytes_remaining']==3866479596
assert cl['comparison_layouts_used_cumulative']==192 and cl['comparison_layouts_remaining']==0
assert al['comparison_layouts_cumulative_ceiling']==152 and j['candidate_attempts_used']==15
assert not O.exists()
tests=read(D/'checks_r1/out/TESTS.json');assert tests['passed'] and tests['tests_run']==395 and tests['skipped']==[]
for v in tests['test_sources']:assert sha(R/'ChatGPT/world_model'/v['path'])==v['sha256']
verify=read(D/'verify_r5/out/VERIFY.json');assert verify['passed'] and verify['retained_tiled_line_variations']==[]
result=read(D/'compare_r3/out/REPORT.json');assert result['qualified_examples']==result['qualified_banks']==result['admitted_area_km2']==0
assert result['mapping_masks_sha256']==verify['mapping_mask_sha256']==sha(D/'compare_r3/out/MAPPING_CHECKS.npz')
assert verify['source_counts']==dict(geomorph_units=1371,geomorph_boundaries=2916,landcover=4257,roads=868)
assert result['areas_km2']['generalized_geometry_hold']==0 and result['areas_km2']['dual_fan_candidate']==48.695
assert sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')==ctl['production_manifest_sha256']
for k in ('source','image','previous_masks'):assert sha(R/result[k+'_path'])==result[k+'_sha256']
detail=read(D/'detail_r1/out/REPORT.json');assert sha(R/detail['image_path'])==verify['image_sha256']
assert detail['covered_pixels']==detail['total_pixels']==verify['image_pixels_checked']==2507904
assert read(D/'DETAIL_INSPECTION.json')['status']=='RAW_DETAIL_INSPECTED_QUALIFICATION_HELD'
owners=[]
for p in sorted(D.glob('*_owner.result.json')):
    v=read(p);assert v['accounting']['active_processes']==0
    assert not any(x.get('result')==str(p) for x in j['owners'])
    owners.append(dict(result=str(p),seconds=v['elapsed_seconds'],state=v['state'],exit_code=v['exit_code'],active_processes=0,
        peak_memory_bytes=v['accounting']['reported_peak_job_memory_bytes'],source='codex_canterbury_core_checks'))
assert len(owners)==len(ctl['jobs'])==16
assert {Path(x['result']).name for x in owners if x['exit_code']!=0}=={f'verify_r{i}_owner.result.json' for i in (1,2,3)}
spent=sum(x['seconds'] for x in owners);assert ctl['unowned_failed_launch_seconds']==0 and spent<540
remaining=round(cl['owned_seconds_remaining']-spent,2);stamp=datetime.now(timezone.utc).isoformat()
for job in ctl['jobs']:
    v=read(D/(job['id']+'_owner.result.json'));assert sha(R/job['worker'])==job['sha256']
    job.update(status=v['state'],elapsed_seconds=v['elapsed_seconds'])
ctl.update(status='CANTERBURY_CORE_MAPPING_CHECKED_QUALIFICATION_HELD',closed_utc=stamp,owned_seconds_charged=spent,
    execution_seconds_charged=spent,owned_seconds_remaining=remaining,new_layouts=0,new_terrain_attempts=0,
    tests_passed=395,tests_skipped=0,retained_failed_owners=3,retained_request_failures=6,source_admissions=0)
save(D/'CONTROL.json',ctl)
record=R/'ChatGPT/world_model/CANTERBURY_CORE_CHECKS_2026-11-13.md'
pointer=('**13 November - Canterbury finer core/works mapping checked; qualification held.** '
    'Complete retained populations verify 1,371 geomorphic units, 2,916 boundaries, 4,257 land-cover features and 868 roads. '
    'Original geometry recovery removes the temporary 922.1925 km2 generalization hold. Final partial exclusions leave 1,394.0875 km2 unqualified landscape/context, '
    'including 48.6950 km2 dual-mapped fan candidate and 352.2725 km2 general-bedrock candidate, not D11/D02 qualified cores. '
    'All final mapping arrays and 2,507,904 finer-image pixels verify; the inspected raw detail shows relict/dissected fans with works and wooded margins. '
    'Local sectors/apex/toe, structural cores, measurement-relevant works and source uncertainty remain open. No new example or bank admission. '
    f'All 16 owners are closed, including three retained verifier failures; six failed mapping responses remain retained. 395 local tests pass, zero skips; {remaining:.2f} owned seconds remain. '
    'No new layout, terrain attempt or elevation acquisition. Layouts192/allowance152 preserve the historical40 overrun; zero newly available. Attempts15/15 and manifestv6 unchanged. '
    'No additional resource allowance requested for this completed pass. Full LP held. Record: ChatGPT/world_model/CANTERBURY_CORE_CHECKS_2026-11-13.md.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    write(p,bom+pointer.encode()+nl*2+raw[len(bom):])
O.mkdir()
for i,p in enumerate((lp,rp)):shutil.copy2(p,O/f'before_{i}_{p.name}')
next_work=('Delineate local fan sectors/apex/toe and contractional structural cores from retained terrain and finer imagery, '
    'prioritizing final fan targets 20493, 21515 and 21529; complete measurement-relevant works and uncertainty before the shared descriptors. '
    'No further national elevation is indicated. Budget the mandatory 300-second suite from the remaining balance; no new layout or terrain attempt available.')
summary=dict(written_utc=stamp,owners_reconciled=16,retained_failed_owners=3,retained_request_failures=6,
    owned_seconds_charged=spent,unowned_failed_launch_seconds=0,execution_seconds_charged=spent,remaining_seconds=remaining,
    tests=395,tests_passed=395,skips=0,full_suite_passed=True,source_counts=verify['source_counts'],
    study_area_km2=2493.0225,combined_partial_holds_km2=1098.935,unqualified_candidate_context_km2=1394.0875,
    fan_agreement_km2=74.2875,fan_after_holds_km2=48.695,bedrock_candidate_after_holds_km2=352.2725,
    original_geometry_complete=True,finer_image_pixels_verified=2507904,final_mapping_arrays_exact=True,
    newly_qualified_examples=0,qualified_new_banks=0,source_admissions=0,new_layouts=0,cumulative_layouts=192,
    recorded_layout_ceiling=152,historical_overrun=40,new_terrain_attempts=0,production_manifest_unchanged=True,full_lp_plate_held=True,
    additional_resources_requested=False,next=next_work)
base=record.read_bytes();paths={p for p in D.rglob('*') if p.is_file()}|{record}|{R/x for x in docs+['README.md']}
entries=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(paths)]
ip,sp=O/'RETENTION.json',O/'CHECKPOINT.json';charge=inventory_size=0;capacity=cl['new_output_bytes_remaining']
for _ in range(16):
    tail=(f'\n## Closed resource checkpoint\n\nAll 16 owners are closed, including three failed verifiers. Six failed request responses and all provisional outputs are retained. '
        f'Exact spend: {spent:.9f} owned seconds; no pre-owner launch charge. **{remaining:.2f} seconds remain**. '
        f'Conservatively inventoried new/changed payload: {charge:,} bytes; **{capacity-charge:,} bytes remain**. '
        'All 395 local tests pass with zero skips under the 300-second cap. The final data-only recovery is separately verified; production and test source identities remain unchanged. '
        'No new layout or terrain attempt: layouts192/allowance152 preserve the historical40 overrun with zero newly available; attempts15/15. '
        'No additional resource request is made for this completed pass.\n')
    write(record,base+tail.encode());row=next(x for x in entries if x['path']==record.relative_to(R).as_posix())
    row.update(bytes=record.stat().st_size,sha256=sha(record));summary.update(new_payload_bytes=charge,remaining_output_bytes=capacity-charge)
    raw=(json.dumps(summary,indent=2)+'\n').encode();total=sum(x['bytes'] for x in entries)+len(raw)+inventory_size
    save(ip,dict(written_utc=stamp,files=entries+[dict(path=sp.relative_to(R).as_posix(),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())],
        inventory_bytes=inventory_size,new_payload_bytes=total,active_owners_uncharged=[]))
    actual=ip.stat().st_size
    if actual==inventory_size and total==charge:break
    inventory_size=actual;charge=sum(x['bytes'] for x in entries)+len(raw)+actual
else:raise AssertionError('Inventory did not stabilize')
write(sp,raw);assert 0<charge<ctl['reservation_output_bytes'] and charge<capacity
j['owners'].extend(owners);j['new_owned_seconds']+=spent
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds']
j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp['charged_seconds_this_cycle']+=spent;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+spent,2);cl['owned_seconds_remaining']=remaining
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+spent,2)
al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-spent,2)
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip))
cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['canterbury_core_checks_20261113']=dict(record=str(record),checkpoint=str(sp),inventory=str(ip),next=next_work)
j['qualification_round_20261110']['next']=next_work;j['status']=fp['status']='CANTERBURY_CORE_MAPPING_CHECKED_QUALIFICATION_HELD';j['written_utc']=stamp
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes'] and ret['new_payload_bytes_since_audit']+charge<50000000000
assert [sha(lp),sha(rp)]==before;save(lp,j)
ret.update(new_payload_bytes_since_audit=ret['new_payload_bytes_since_audit']+charge,current_free_disk_bytes=free,written_utc=stamp)
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp));save(rp,ret)
print(json.dumps(summary,indent=2))
