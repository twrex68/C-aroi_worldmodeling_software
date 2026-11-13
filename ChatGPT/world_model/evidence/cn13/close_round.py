"""Close cn13 once using the established cf13 transaction and inventory.

REUSE CHECK: cf13/close_round.py supplies ledger compare-and-swap, root pointers
and stable retention accounting. This successor only binds the current evidence
and proposal. Closed cf13 evidence cannot be edited; no accounting framework is
added. The proposed next-pass allowance is never credited by this script.
"""
from datetime import datetime,timezone
from pathlib import Path
import hashlib,json,os,shutil
D=Path(__file__).resolve().parent;R=D.parents[3];O=D/'checkpoint'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,raw):
    tmp=p.with_name(p.name+'.cn13.tmp')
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
assert len(j['owners'])==968 and cl['owned_seconds_remaining']==341.27 and cl['new_output_bytes_remaining']==3761110082
assert cl['comparison_layouts_used_cumulative']==192 and cl['comparison_layouts_remaining']==0
assert al['comparison_layouts_cumulative_ceiling']==152 and j['candidate_attempts_used']==15 and not O.exists()
tests=read(D/'checks_r1/out/TESTS.json');assert tests['passed'] and tests['tests_run']==395 and tests['skipped']==[]
for v in tests['test_sources']:assert sha(R/'ChatGPT/world_model'/v['path'])==v['sha256']
support=read(D/'support_r1/out/REPORT.json');assert support['qualified_examples']==0 and not support['descriptor_values_measured']
for m in support['shared_modules']:assert sha(R/m['path'])==m['sha256']
assert sha(R/'ChatGPT/world_model/evidence/cf13/compare_r3/out/MAPPING_CHECKS.npz')==support['mapping_masks_sha256']
for vjob,ijob in (('verify_r1','detail_r1'),('verify_east_r1','detail_east_r1')):
    v=read(D/vjob/'out/VERIFY.json');im=read(D/ijob/'out/REPORT.json')
    assert v['passed'] and v['support_masks_sha256']==support['support_masks_sha256']==sha(D/'support_r1/out/SUPPORT_MASKS.npz')
    assert v['image_sha256']==im['image_sha256']==sha(R/im['image_path'])
    assert v['image_pixels_verified']==im['covered_pixels']==im['total_pixels']
assert read(D/'INSPECTION.json')['status']=='TWO_RAW_DETAILS_INSPECTED_NO_CORE_ADMISSION'
assert sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')==ctl['production_manifest_sha256']
owners=[]
for p in sorted(D.glob('*_owner.result.json')):
    v=read(p);assert v['accounting']['active_processes']==0 and v['exit_code']==0
    assert not any(x.get('result')==str(p) for x in j['owners'])
    owners.append(dict(result=str(p),seconds=v['elapsed_seconds'],state=v['state'],exit_code=v['exit_code'],active_processes=0,
        peak_memory_bytes=v['accounting']['reported_peak_job_memory_bytes'],source='codex_canterbury_fan_support'))
assert len(owners)==len(ctl['jobs'])==6
spent=sum(x['seconds'] for x in owners);assert ctl['unowned_failed_launch_seconds']==0 and spent<340
remaining=round(cl['owned_seconds_remaining']-spent,2);stamp=datetime.now(timezone.utc).isoformat()
wall=(datetime.fromisoformat(stamp)-datetime.fromisoformat(ctl['written_utc'])).total_seconds()
plan=read(D/'NEXT_ROUND_PLAN.json');assert plan['status']=='PROPOSED_NOT_APPROVED'
assert plan['starting_owned_seconds_after_cn13']==remaining and remaining+400>=580
for job in ctl['jobs']:
    v=read(D/(job['id']+'_owner.result.json'));assert sha(R/job['worker'])==job['sha256']
    job.update(status=v['state'],elapsed_seconds=v['elapsed_seconds'])
ctl.update(status='CANTERBURY_FAN_SUPPORT_LIMITS_VERIFIED',closed_utc=stamp,owned_seconds_charged=spent,
    execution_seconds_charged=spent,owned_seconds_remaining=remaining,new_layouts=0,new_terrain_attempts=0,
    tests_passed=395,tests_skipped=0,retained_failed_owners=0,request_failures=0,source_admissions=0)
save(D/'CONTROL.json',ctl)
record=R/'ChatGPT/world_model/CANTERBURY_FAN_SUPPORT_2026-11-13.md'
pointer=('**13 November - Canterbury fan support limits verified; next retained-source pass proposed.** '
    'The unchanged 48.6950 km2 fan candidate has zero complete 1 km/4 km windows on the registered grid. Four off-phase 1 km centres are reported, not selected by shifting the grid. '
    'The 352.2725 km2 general-bedrock candidate has 110 registered 1 km opportunities, still not a D02 core. '
    'Two inspected 4 m raw details verify all 6,155,748 pixels and show multi-feeder/relict fan sectors with works. '
    'Independent summed-area, interval and component checks verify five support masks and ten window masks. Missing broad windows do not impose a new core-area minimum or reject all D11 evidence. '
    f'All six owners closed without failure; 395 local tests pass, zero skips; {remaining:.2f} owned seconds remain. '
    'No new admission, terrain, styled layout or elevation acquisition; manifestv6 and full LP hold unchanged. Layouts192/allowance152 retain historical40 overrun; attempts15/15. '
    'A separate 580-second retained Guadix D11/Canterbury D02 pass requests +400 seconds and 100 MB from existing storage, with no layout or terrain attempt. That new increase is not approved or credited. '
    'Record: ChatGPT/world_model/CANTERBURY_FAN_SUPPORT_2026-11-13.md.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    write(p,bom+pointer.encode()+nl*2+raw[len(bom):])
O.mkdir()
for i,p in enumerate((lp,rp)):shutil.copy2(p,O/f'before_{i}_{p.name}')
next_work=('The prepared cn13/NEXT_ROUND_PLAN.json requests +400 seconds for a 580-second retained Guadix D11 role/source and Canterbury D02 structural-core pass. '
    '100 MB uses existing storage; no terrain attempt, layout or new elevation. Preserve the 300-second test reserve. Do not credit or execute the proposed increase without author approval.')
summary=dict(written_utc=stamp,owners_reconciled=6,retained_failed_owners=0,request_failures=0,wall_seconds_since_reservation=wall,
    owned_seconds_charged=spent,unowned_failed_launch_seconds=0,execution_seconds_charged=spent,remaining_seconds=remaining,
    tests=395,tests_passed=395,skips=0,full_suite_passed=True,fan_candidate_km2=48.695,
    registered_fan_1km_windows=0,registered_fan_4km_windows=0,off_phase_fan_1km_centres=4,registered_bedrock_1km_opportunities=110,
    image_pixels_verified=6155748,independent_support_verification=True,newly_qualified_examples=0,qualified_new_banks=0,source_admissions=0,
    new_layouts=0,cumulative_layouts=192,recorded_layout_ceiling=152,historical_overrun=40,new_terrain_attempts=0,
    production_manifest_unchanged=True,full_lp_plate_held=True,next_pass_additional_seconds_requested=400,next_pass_approved=False,next=next_work)
base=record.read_bytes();paths={p for p in D.rglob('*') if p.is_file()}|{record}|{R/x for x in docs+['README.md']}
entries=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(paths)]
round_files=sum(p.is_file() for p in D.rglob('*'))+2
ip,sp=O/'RETENTION.json',O/'CHECKPOINT.json';charge=inventory_size=0;capacity=cl['new_output_bytes_remaining']
for _ in range(16):
    tail=(f'\n## Closed resource checkpoint\n\nAll six owners are closed with no failed workers or requests. All 395 local tests pass, zero skips. '
        f'**{remaining:.2f} seconds and {capacity-charge:,} bytes remain.** No new layout or terrain attempt. '
        'The separate +400-second next-pass request is not credited; its 580-second reservation includes the full 300-second test cap.\n\n'
        f'Wall-clock since reservation: {wall:.3f} seconds through this checkpoint.\n'
        f'Compute and disk consumed: {spent:.9f} owned seconds; {charge:,} conservatively inventoried bytes; no pre-owner launch charge.\n'
        f'Files added: {round_files} retained round files plus this work record; root/ledger edits are inventoried.\n'
        'Product value: measured where Canterbury can and cannot supply carver evidence, preventing a multi-feeder apron or fragmented masks from becoming invented fan targets.\n')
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
j['canterbury_fan_support_20261113']=dict(record=str(record),checkpoint=str(sp),inventory=str(ip),next_plan=str(D/'NEXT_ROUND_PLAN.json'),next=next_work)
j['qualification_round_20261110']['next']=next_work;j['status']=fp['status']='CANTERBURY_FAN_SUPPORT_LIMITS_VERIFIED';j['written_utc']=stamp
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes'] and ret['new_payload_bytes_since_audit']+charge<50000000000
assert [sha(lp),sha(rp)]==before;save(lp,j)
ret.update(new_payload_bytes_since_audit=ret['new_payload_bytes_since_audit']+charge,current_free_disk_bytes=free,written_utc=stamp)
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp));save(rp,ret)
print(json.dumps(summary,indent=2))
