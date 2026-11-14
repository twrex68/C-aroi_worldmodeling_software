"""Close the bounded imagery pass; retain failures and charge advisory separately."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, os, shutil
D=Path(__file__).resolve().parent; R=D.parents[3]; O=D/'checkpoint'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p, raw):
    temp=p.with_name(p.name+'.fdclose.tmp')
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
assert len(j['owners'])==1038 and cl['owned_seconds_remaining']==175.79 and cl['new_output_bytes_remaining']==3167709716
assert cl['comparison_layouts_used_cumulative']==193 and cl['comparison_layouts_remaining']==0
assert al['comparison_layouts_cumulative_ceiling']==153 and j['candidate_attempts_used']==15
attp=R/'ChatGPT/world_model/attestations/20261113_fd13_local.json';att=read(attp)
assert att['passed'] and att['tests_run']==395 and att['skips']==[] and not att['full_suite_rerun'] and att['evidence_only_carry_forward']
for f in att['files']:assert sha(R/f['path'])==f['sha256'],f['path']
for f in read(R/'ChatGPT/world_model/evidence/di13/TEST_INPUTS_BEFORE.json')['files']:assert sha(R/f['path'])==f['sha256'],f['path']
ver=read(D/'verify_drainage_r1/out/VERIFY.json');assert ver['passed'];review=read(D/'SCIENTIFIC_REVIEW.json')
for f in review['files']:assert sha(R/f['path'])==f['sha256'],f['path']
assert sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')==ctl['production_manifest_sha256']
assert ret['new_payload_bytes_since_audit']==79622541
owners=[]
for p in sorted(D.glob('*_owner.result.json')):
    v=read(p);assert v['accounting']['active_processes']==0
    assert not any(x.get('result')==str(p) for x in j['owners'])
    owners.append(dict(result=str(p),seconds=v['elapsed_seconds'],state=v['state'],exit_code=v['exit_code'],
        active_processes=0,peak_memory_bytes=v['accounting']['reported_peak_job_memory_bytes'],source='codex_fan_qualification_drainage_diagnosis'))
assert len(owners)==len(ctl['jobs'])==10 and sum(x['exit_code']!=0 for x in owners)==2 and ctl['unowned_failed_launch_seconds']==0
failed_requests=1
owned=sum(x['seconds'] for x in owners);advisory=0.0
spent=owned+advisory;assert spent<ctl['reservation_owned_seconds']
remaining=round(ctl['starting_owned_seconds']-spent,2)
stamp=datetime.now(timezone.utc).isoformat();wall=(datetime.fromisoformat(stamp)-datetime.fromisoformat(ctl['written_utc'])).total_seconds()
for job in ctl['jobs']:
    v=read(D/(job['id']+'_owner.result.json'));assert sha(R/job['worker'])==job['sha256']
    job.update(status=v['state'],elapsed_seconds=v['elapsed_seconds'])
status='DRAINAGE_CAUSES_VERIFIED_DATED_FAN_QUALIFICATION_OPEN_REPAIR_ALLOWANCE_PENDING'
ctl.update(status=status,closed_utc=stamp,owned_seconds_charged=owned,advisory_seconds_charged=advisory,
    total_processing_seconds_charged=spent,owned_seconds_remaining=remaining,new_layouts=0,new_terrain_attempts=0,
    tests_passed=395,tests_skipped=0,retained_failed_owners=2,request_failures=1,source_admissions=0)
save(D/'CONTROL.json',ctl)
next_work=('Pending +400 seconds for the prepared 500-second finite-cut/fixed-outflow repair, retained fan qualification and fresh 300-second local suite. No terrain attempt, layout or elevation requested. No credit until author approval. Full LP and source admissions remain held.')
record=R/'ChatGPT/world_model/FAN_QUALIFICATION_AND_DRAINAGE_DIAGNOSIS_2026-11-13.md'
base=record.read_bytes().split(b'\nWall-clock: pending')[0]
assert hashlib.sha256(base).hexdigest()==review['scientific_record_prefix_sha256']
pointer=('**13 November - saved inland drainage causes verified; Death Valley post-flood sector checked.** '
 'Independent full-grid union-find agrees exactly with minimum-barrier diagnosis for all 121,671 sinks. Finite-cut bounds make 95,576 sinks, collecting 7,810,302 cells, impossible to drain by the retained cut-only repair. '
 'The receiving-only floor misses this constraint. Initialization also isolates the unchanged 308.086334 m fixed pilot anchor; height custody alone did not preserve outflow. '
 'No constructor, real repair or new terrain was run. Four locked 15 June 2024 USDA frames provide 71.55 km2 complete-cell fan detail; all 17,780,000 new comparison pixels and one million mask cells verify. '
 'Eight undated overviews were excluded. Additional channel/ambiguous-track holds leave 121.990 km2 unqualified alluvial interior and 2,362.850 km2 landscape/context; exact roles, works, dates and profiles remain open. '
 'Ten owners closed, including two retained failures and one HTTP400 image-link failure. The direct-image endpoint recovered the same dated view. '
 f'395-test zero-skip Windows evidence is carried forward, not rerun; all 10,934 source inputs unchanged. {remaining:.2f} owned seconds remain. '
 'No source admission, layout or terrain attempt. Layouts193/allowance153 preserve historical40 overrun, zero available; attempts15/15 and manifestv6 unchanged. '
 'A concrete 500-second repair/source/test pass requests +400 seconds and 100 MB from existing storage, with no terrain/layout/elevation. Pending, uncredited. '
 'Record: ChatGPT/world_model/FAN_QUALIFICATION_AND_DRAINAGE_DIAGNOSIS_2026-11-13.md.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b''
    nl=b'\r\n' if b'\r\n' in raw else b'\n';write(p,bom+pointer.encode()+nl*2+raw[len(bom):])
O.mkdir()
for i,p in enumerate((lp,rp)):shutil.copy2(p,O/f'before_{i}_{p.name}')
summary=dict(written_utc=stamp,owners_reconciled=10,retained_failed_owners=2,request_failures=1,
    wall_seconds_since_reservation=wall,owned_seconds_charged=owned,advisory_seconds_charged=advisory,
    total_processing_seconds_charged=spent,unowned_failed_launch_seconds=0,remaining_seconds=remaining,
    tests=395,skips=0,full_suite_rerun=False,local_attestation=attp.relative_to(R).as_posix(),local_attestation_sha256=sha(attp),
    imagery_pixels_verified=17780000,registered_study_cells_verified=1000000,source_admissions=0,newly_qualified_banks=0,
    new_layouts=0,layouts_available=0,new_terrain_attempts=0,production_manifest_unchanged=True,full_lp_plate_held=True,
    prior_retention_audit_preserved=True,reclaimed_bytes=0,next=next_work)
paths={p for p in D.rglob('*') if p.is_file()}|{record,attp,R/'README.md',R/'ChatGPT/world_model/attestations/README.md'}|{R/x for x in docs}
entries=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(paths)]
round_files=sum(p.is_file() for p in D.rglob('*'))+2
ip,sp=O/'RETENTION.json',O/'CHECKPOINT.json';charge=size=0;capacity=cl['new_output_bytes_remaining']
for _ in range(16):
    tail=(f'\n## Closed validation and resources\n\nAll ten jobs are closed, including two retained failures. One HTTP400 image-link failure is retained; the direct image endpoint succeeded. '
        'The [local attestation](attestations/20261113_fd13_local.json) carries forward the 395-test, zero-skip Windows run after verifying all 10,934 input hashes and the exact file set. No fresh full-suite run or hosted CI. '
        'The independent saved-drainage and dated-sector verifiers passed. '
        f'**{remaining:.2f} processing seconds and {capacity-charge:,} output bytes remain.** No new layout or terrain attempt. '
        'Layouts193/allowance153 retain the historical40 overrun; attempts15/15. The separate +400-second proposal is pending and uncredited. '
        'The prior retention audit and 9.6-second advisory charge remain preserved; this round adds no advisory charge.\n\n'
        f'Wall-clock since reservation: {wall:.3f} seconds through this checkpoint.\n'
        f'Compute and disk consumed: {owned:.9f} owned seconds; {charge:,} conservatively inventoried bytes.\n'
        f'Files added: {round_files} retained round files plus work record and attestation; shared metadata edits inventoried.\n'
        'Product value: two verified causes replace a speculative terrain retry; dated post-flood imagery narrows source uncertainty without promoting incomplete evidence.\n')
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
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds']+j['non_owner_advisory_seconds_charged']
j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
j['execution_charge_formula']='new_owned_seconds + unowned_failed_launch_seconds + non_owner_advisory_seconds_charged; current available allowance is close_20261109.owned_seconds_remaining'
fp['charged_seconds_this_cycle']+=spent;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+spent,2);cl['owned_seconds_remaining']=remaining
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+spent,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-spent,2)
cl['comparison_layouts_used_cumulative']=193;cl['comparison_layouts_remaining']=0
# No new layout: retain the existing allowance and history.
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge
cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['fan_qualification_drainage_diagnosis_20261113']=dict(record=str(record),checkpoint=str(sp),inventory=str(ip),attestation=str(attp),next=next_work)
j['qualification_round_20261110']['next']=next_work;j['status']=fp['status']=status;j['written_utc']=stamp
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes']
assert [sha(lp),sha(rp)]==before;save(lp,j)
ret['new_payload_bytes_since_audit']+=charge
ret.update(current_free_disk_bytes=free,written_utc=stamp)
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,
    written_utc=stamp,included_in_audit_closing_baseline=False));save(rp,ret)
print(json.dumps(summary,indent=2))
