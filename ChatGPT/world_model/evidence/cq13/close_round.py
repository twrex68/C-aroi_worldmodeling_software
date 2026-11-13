"""Close cq13 exactly once, preserving failed owners and scientific holds."""
from datetime import datetime,timezone
from pathlib import Path
import hashlib,json,os,shutil
D=Path(__file__).resolve().parent;R=D.parents[3];O=D/'checkpoint'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,raw):
    tmp=p.with_name(p.name+'.cq13.tmp')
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
assert len(j['owners'])==942 and cl['owned_seconds_remaining']==857.79 and cl['new_output_bytes_remaining']==3912356867
assert cl['comparison_layouts_used_cumulative']==191 and cl['comparison_layouts_remaining']==1
assert al['comparison_layouts_cumulative_ceiling']==152 and j['candidate_attempts_used']==15
assert not O.exists()
tests=read(D/'checks_r1/out/TESTS.json');assert tests['passed'] and tests['tests_run']==395 and tests['skipped']==[]
for v in tests['test_sources']:assert sha(R/'ChatGPT/world_model'/v['path'])==v['sha256']
verify=read(D/'verify_r2/out/VERIFY.json');assert verify['passed'] and verify['verified_survey_items']==571
result=read(D/'masks_final_r1/out/REPORT.json');assert result['qualified_examples']==result['qualified_banks']==result['admitted_area_km2']==0
assert result['review_masks_sha256']==verify['review_mask_sha256']==sha(D/'masks_final_r1/out/REVIEW_MASKS.npz')
layout=read(D/'render_r1/out/LAYOUT.json');inspection=read(D/'INSPECTION.json')
assert sha(R/layout['path'])==layout['sha256']==inspection['plate_sha256']==ctl['layout_permit']['sha256']
assert inspection['all_panels_visible'] and inspection['text_legible'] and not inspection['scientific_qualification']
assert ctl['layout_permit']['state']=='saved' and layout['new_layouts']==1
assert sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')==ctl['production_manifest_sha256']
for k in ('source','image'):assert sha(R/result[k+'_path'])==result[k+'_sha256']
owners=[]
for p in sorted(D.glob('*_owner.result.json')):
    v=read(p);assert v['accounting']['active_processes']==0
    assert not any(x.get('result')==str(p) for x in j['owners'])
    owners.append(dict(result=str(p),seconds=v['elapsed_seconds'],state=v['state'],exit_code=v['exit_code'],active_processes=0,
        peak_memory_bytes=v['accounting']['reported_peak_job_memory_bytes'],source='codex_canterbury_source_qualification'))
assert len(owners)==len(ctl['jobs'])==10
assert sum(x['exit_code']!=0 for x in owners)==2
assert {Path(x['result']).name for x in owners if x['exit_code']!=0}=={'masks_prepare_r1_owner.result.json','verify_r1_owner.result.json'}
spent=sum(x['seconds'] for x in owners);assert ctl['unowned_failed_launch_seconds']==0
assert spent<ctl['reservation_owned_seconds']==840
remaining=round(cl['owned_seconds_remaining']-spent,2);stamp=datetime.now(timezone.utc).isoformat()
for job in ctl['jobs']:
    v=read(D/(job['id']+'_owner.result.json'));assert sha(R/job['worker'])==job['sha256']
    job.update(status=v['state'],elapsed_seconds=v['elapsed_seconds'])
ctl.update(status='CANTERBURY_PARTIAL_QUALIFICATION_REVIEWED',closed_utc=stamp,owned_seconds_charged=spent,
    execution_seconds_charged=spent,owned_seconds_remaining=remaining,new_layouts=1,new_terrain_attempts=0,
    tests_passed=395,tests_skipped=0,retained_failed_owners=2,retained_http_failures=1,
    rejected_provisional_passes=1,source_admissions=0)
save(D/'CONTROL.json',ctl)
record=R/'ChatGPT/world_model/CANTERBURY_SOURCE_QUALIFICATION_2026-11-13.md'
pointer=('**13 November - Canterbury partial qualification masks reviewed; bank admission held.** '
    'The authorized pass verifies 571/584 frozen survey items with zero identity mismatches; the 13 unresolved items are conservatively held within 0.4675 km2 of BY22. '
    'Six possible survey collections touch the study, but footprints do not establish pixel priority. '
    'The corrected fan/scree taxonomy leaves 97.6700 km2 mapped fan interior and 93.2075 km2 after known partial holds. '
    'The inspected single R117 layout shows the unchanged 2,493.0225 km2 study, roles, structures and 477.3500 km2 combined holds; the remaining 2,015.6725 km2 is unqualified candidate/context. '
    'Exact D02 core and D11 apex/toe boundaries, complete works screening and local role/source uncertainty remain open. No new example or bank admission. '
    f'All ten owners are closed, including two retained worker failures; 395 local tests pass, zero skips; {remaining:.2f} owned seconds remain. '
    'Layouts 192 against allowance152 retain the historical40 overrun; zero newly available. Attempts15/15 and manifestv6 unchanged. '
    'No further resource allowance is requested for this completed pass. Full LP remains held. '
    'Record: ChatGPT/world_model/CANTERBURY_SOURCE_QUALIFICATION_2026-11-13.md.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    write(p,bom+pointer.encode()+nl*2+raw[len(bom):])
O.mkdir()
for i,p in enumerate((lp,rp)):shutil.copy2(p,O/f'before_{i}_{p.name}')
next_work=('Use retained terrain/imagery and local geological evidence to delineate D11 fan apex/toe and D02 structural core, '
    'complete measurement-relevant works exclusions and bound role uncertainty. Do not acquire more national elevation or count the partial remainder as eligible. '
    'No further allowance assumed; no new layout or terrain attempt available. Prepare a bounded continuation within the remaining balance before execution.')
summary=dict(written_utc=stamp,owners_reconciled=10,retained_failed_owners=2,retained_http_failures=1,rejected_provisional_passes=1,
    owned_seconds_charged=spent,unowned_failed_launch_seconds=0,execution_seconds_charged=spent,remaining_seconds=remaining,
    tests=395,tests_passed=395,skips=0,full_suite_passed=True,verified_survey_items=571,unresolved_survey_items=13,
    unresolved_source_hold_km2=.4675,study_area_km2=2493.0225,combined_partial_holds_km2=477.35,
    unqualified_candidate_context_km2=2015.6725,fan_mapped_interior_km2=97.67,fan_after_partial_holds_km2=93.2075,
    newly_qualified_examples=0,qualified_new_banks=0,source_admissions=0,new_layouts=1,cumulative_layouts=192,
    recorded_layout_ceiling=152,historical_overrun=40,new_terrain_attempts=0,production_manifest_unchanged=True,full_lp_plate_held=True,
    additional_resources_requested=False,next=next_work)
base=record.read_bytes();paths={p for p in D.rglob('*') if p.is_file()}|{record}|{R/x for x in docs+['README.md']}
entries=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(paths)]
ip,sp=O/'RETENTION.json',O/'CHECKPOINT.json';charge=inventory_size=0;capacity=cl['new_output_bytes_remaining']
for _ in range(16):
    tail=(f'\n## Closed resource checkpoint\n\nAll ten owners are closed, including both failed workers and the retained HTTP timeout. '
        f'Exact spend: {spent:.9f} owned seconds; no pre-owner launch charge. **{remaining:.2f} seconds remain**. '
        f'Conservatively inventoried new/changed payload: {charge:,} bytes; **{capacity-charge:,} bytes remain**. '
        'All 395 local tests pass with zero skips under the 300-second cap. One reviewed layout is charged: cumulative192 against allowance152, preserving the historical40 overrun and leaving zero newly available. '
        'Terrain attempts remain15/15. No further resource request is made for this completed pass.\n')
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
cl['comparison_layouts_used_cumulative']=192;cl['comparison_layouts_remaining']=0
cl['layout_note']+=' | cq13 saved and inspected one authorized Canterbury partial-qualification review: 192 used, allowance152, historical40 overrun unchanged, zero newly available.'
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip))
cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['canterbury_source_qualification_20261113']=dict(record=str(record),checkpoint=str(sp),inventory=str(ip),review=str(R/layout['path']),next=next_work)
j['qualification_round_20261110']['next']=next_work;j['status']=fp['status']='CANTERBURY_PARTIAL_QUALIFICATION_REVIEWED';j['written_utc']=stamp
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes'] and ret['new_payload_bytes_since_audit']+charge<50000000000
assert [sha(lp),sha(rp)]==before;save(lp,j)
ret.update(new_payload_bytes_since_audit=ret['new_payload_bytes_since_audit']+charge,current_free_disk_bytes=free,written_utc=stamp)
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp));save(rp,ret)
print(json.dumps(summary,indent=2))
