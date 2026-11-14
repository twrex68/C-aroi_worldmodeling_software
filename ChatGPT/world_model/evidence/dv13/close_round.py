"""Close dv13 through the existing gc13 accounting/inventory transaction.

Administrative metadata only. No approval is credited, no source mask is
changed, and the complete local pass is bound to pre/post source identities.
"""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil
D=Path(__file__).resolve().parent;R=D.parents[3];O=D/'checkpoint'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,raw):
    tmp=p.with_name(p.name+'.dvclose.tmp')
    with tmp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(tmp,p)
def save(p,v):
    old=p.read_bytes() if p.exists() else b'';raw=(json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode()
    if b'\r\n' in old:raw=raw.replace(b'\n',b'\r\n')
    write(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+raw)
ctl=read(D/'CONTROL.json');lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json';rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before=[sha(lp),sha(rp)];assert before==[ctl['ledger_before_sha256'],ctl['retention_before_sha256']] and not O.exists()
j,ret=read(lp),read(rp);fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==1000 and cl['owned_seconds_remaining']==360.02 and cl['new_output_bytes_remaining']==3623731976
assert cl['comparison_layouts_used_cumulative']==192 and cl['comparison_layouts_remaining']==0 and j['candidate_attempts_used']==15
attp=R/'ChatGPT/world_model/attestations/20261113_dv13_local.json';att=read(attp)
assert att['passed'] and att['tests_run']==395 and att['skips']==[] and att['full_suite_rerun']
for f in att['files']:assert sha(R/f['path'])==f['sha256'],f['path']
for f in read(D/'TEST_INPUTS_BEFORE.json')['files']:assert sha(R/f['path'])==f['sha256'],f['path']
ver=read(D/'verify_r1/out/VERIFY.json');assert ver['passed']
assert read(D/'provenance_r1/out/REPORT.json')['source_admissions']==0
assert sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')==ctl['production_manifest_sha256']
owners=[]
for p in sorted(D.glob('*_owner.result.json')):
    v=read(p);assert v['accounting']['active_processes']==0
    assert not any(x.get('result')==str(p) for x in j['owners'])
    owners.append(dict(result=str(p),seconds=v['elapsed_seconds'],state=v['state'],exit_code=v['exit_code'],active_processes=0,
        peak_memory_bytes=v['accounting']['reported_peak_job_memory_bytes'],source='codex_death_valley_source_screen'))
assert len(owners)==len(ctl['jobs'])==10 and sum(x['exit_code']!=0 for x in owners)==1 and ctl['unowned_failed_launch_seconds']==0
spent=sum(x['seconds'] for x in owners);assert spent<ctl['reservation_owned_seconds']
remaining=round(cl['owned_seconds_remaining']-spent,2);stamp=datetime.now(timezone.utc).isoformat()
wall=(datetime.fromisoformat(stamp)-datetime.fromisoformat(ctl['written_utc'])).total_seconds()
for job in ctl['jobs']:
    v=read(D/(job['id']+'_owner.result.json'));assert sha(R/job['worker'])==job['sha256'];job.update(status=v['state'],elapsed_seconds=v['elapsed_seconds'])
status='DEATH_VALLEY_PROVENANCE_VERIFIED_TERRAIN_QUALIFICATION_PENDING'
ctl.update(status=status,closed_utc=stamp,owned_seconds_charged=spent,owned_seconds_remaining=remaining,new_layouts=0,new_terrain_attempts=0,tests_passed=395,tests_skipped=0,retained_failed_owners=1,request_failures=0,source_admissions=0)
save(D/'CONTROL.json',ctl)
next_work=('Proceed to the bounded Death Valley 30 m acquisition and source-qualification plan only after the separate +400 seconds and one-layout allowance. '
    'First verify the 30 m derivative spatial lineage and local quality polygons; do not transfer the 10 m provenance uncritically. '
    'No repeat roster approval, terrain attempt or additional storage allowance is requested.')
plan=dict(status='PROPOSED_NOT_APPROVED_NOT_CREDITED',purpose='Acquire and qualify the accepted Death Valley D11 study at <=50 m source spacing, with one conditional review layout.',
    available_owned_seconds=remaining,requested_additional_owned_seconds=400,total_owned_seconds_cap=620,additional_output_bytes=0,reserve_existing_output_bytes=500000000,
    terrain_attempts_requested=0,layouts_requested=1,layout_conditions='One R117 source-role/exclusion review only if complete source and imagery evidence supports a meaningful plate; no replacement renders.',
    stages=[dict(name='30 m lineage and local project quality',seconds=40),dict(name='bounded native 30 m DEM acquisition',seconds=80),dict(name='geology and dated imagery',seconds=80),dict(name='50 m support, roles and exclusions',seconds=50),dict(name='independent verification',seconds=30),dict(name='conditional review layout',seconds=20),dict(name='diagnosed non-terrain contingency',seconds=20),dict(name='required complete local suite',seconds=300)],
    source_bounds='Unchanged approved 50 km study / 65 km context; no expansion.',
    dem_assets=read(D/'reconcile_r1/out/REPORT.json')['groups'][1]['items'],dem_listed_bytes=212693983,dem_network_bytes_cap=240000000,
    auxiliary_network_bytes_cap=120000000,total_network_bytes_cap=360000000,aggregate_cpu_count=4,memory_bytes=4294967296,min_free_C_bytes=68719476736,
    required_gates=['Verify all four 30 m spatial sidecars and raw grid headers before claiming shared source lineage.','Map relevant work-unit confidence, temporal, snow and water polygons; reconcile metadata date conflicts.','Use actual native 30 m data and complete eligible 50 m support; no coarse upsampling or invented uncertainty weights.','Keep mapped fan sectors/apex/toe separate from salt floor, bedrock, works and uncertain boundaries.','Complete dated imagery coverage and fine boundary checks; regional 1:100000 geology alone cannot qualify 50 m boundaries.','Report eligible landscape size separately from fan-core measures and bank counts; no admission if unresolved.','Keep Great Basin regional reuse and USGS concentration explicit.','No automatic finer-DEM fallback, footprint expansion, terrain generation or replacement layout.'],
    frozen_inputs=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p)) for p in [D/'reconcile_r1/out/REPORT.json',D/'provenance_r1/out/REPORT.json',D/'project_r1/out/REPORT.json',D/'verify_r1/out/VERIFY.json',R/'ChatGPT/world_model/evidence/ncr13/catalogue_r1/out/catalogue/D11/LONG_LIST.json']])
assert sum(x['seconds'] for x in plan['stages'])==620 and remaining+400>=620
save(D/'NEXT_ROUND_PLAN.json',plan)
record=R/'ChatGPT/world_model/DEATH_VALLEY_SOURCE_SCREEN_2026-11-13.md'
pointer=('**13 November - Death Valley source lineage verified; acquisition/qualification proposed.** '
    'All 41 spatial sidecar features and 109,559 vertices verify. Independent scanline masks assign all 1,000,000 nominal 50 m study-cell centres to CA_FEMAR9Southeast_D24 (2024-2025), with zero provenance gaps/overlaps. '
    'This is not raster validity or eligible area. Current catalogue entries retain dated historical paths; 10 m XML date ranges conflict with newer spatial lineage and remain explicit. '
    'Four 30 m files total 212,693,983 listed bytes, versus 1,743,996,938 for 10 m. SIM3013 regional geology covers 1,391.437625 km2 of the study; 1,108.558126 km2 is outside it. '
    'Ten owners closed, including one diagnosed path-assumption failure; all provider HTTP requests succeeded. '
    f'395 fresh local tests pass, zero skips; all 10,934 pre/post input hashes match. {remaining:.2f} owned seconds remain. '
    'No elevation acquisition, admission, terrain or styled layout; manifest v6 and full LP hold unchanged. Layouts 192/allowance 152 retain historical 40 overrun; attempts 15/15. '
    'A new 620-second pass proposes +400 seconds, one review layout and 500 MB from existing storage for bounded 30 m acquisition, imagery/quality exclusions and qualification. That increase and layout are unapproved and uncredited. '
    'Record: ChatGPT/world_model/DEATH_VALLEY_SOURCE_SCREEN_2026-11-13.md. Plan: ChatGPT/world_model/evidence/dv13/NEXT_ROUND_PLAN.json.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n';write(p,bom+pointer.encode()+nl*2+raw[len(bom):])
O.mkdir()
for i,p in enumerate((lp,rp)):shutil.copy2(p,O/f'before_{i}_{p.name}')
summary=dict(written_utc=stamp,owners_reconciled=10,retained_failed_owners=1,request_failures=0,wall_seconds_since_reservation=wall,owned_seconds_charged=spent,
    unowned_failed_launch_seconds=0,remaining_seconds=remaining,tests=395,skips=0,local_attestation=attp.relative_to(R).as_posix(),local_attestation_sha256=sha(attp),
    nominal_source_cells=1000000,source_features=41,source_vertices=109559,map_intersection_km2=1391.4376254136157,source_admissions=0,newly_qualified_banks=0,new_layouts=0,new_terrain_attempts=0,
    production_manifest_unchanged=True,full_lp_plate_held=True,next=next_work)
base=record.read_bytes().split(b'\nWall-clock: pending')[0]
paths={p for p in D.rglob('*') if p.is_file()}|{record,attp,R/'ChatGPT/world_model/attestations/README.md'}|{R/x for x in docs}
entries=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(paths)]
round_files=sum(p.is_file() for p in D.rglob('*'))+2;ip,sp=O/'RETENTION.json',O/'CHECKPOINT.json';charge=size=0;capacity=cl['new_output_bytes_remaining']
for _ in range(16):
    tail=(f'\n## Closed local validation and resources\n\nAll ten owners are closed, including the retained Current-path assumption failure. The fresh complete local run passes 395 tests, zero skips. '
        'The [attestation](attestations/20261113_dv13_local.json) binds all 10,934 pre/post input identities. No hosted CI is used. '
        f'**{remaining:.2f} owned seconds and {capacity-charge:,} output bytes remain.** No allowance was added for this completed pass. The next 620-second pass requests +400 seconds and one conditional review layout, with 500 MB from existing storage; those permissions are pending and uncredited. '
        'The [next-pass plan](evidence/dv13/NEXT_ROUND_PLAN.json) binds the four candidate 30 m products, unchanged footprint, limits and qualification gates.\n\n'
        f'Wall-clock since reservation: {wall:.3f} seconds through this checkpoint.\n'
        f'Compute and disk consumed: {spent:.9f} owned seconds; {charge:,} conservatively inventoried bytes; no pre-owner charge.\n'
        f'Files added: {round_files} retained round files plus work record and attestation; shared metadata edits are inventoried.\n'
        'Product value: modern lidar provenance and an economical source route are pinned while terrain eligibility remains separate.\n')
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
j['death_valley_source_screen_20261113']=dict(record=str(record),checkpoint=str(sp),inventory=str(ip),attestation=str(attp),next=next_work)
j['qualification_round_20261110']['next']=next_work;j['status']=fp['status']=status;j['written_utc']=stamp
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes'] and ret['new_payload_bytes_since_audit']+charge<50000000000
assert [sha(lp),sha(rp)]==before;save(lp,j)
ret.update(new_payload_bytes_since_audit=ret['new_payload_bytes_since_audit']+charge,current_free_disk_bytes=free,written_utc=stamp)
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp));save(rp,ret)
print(json.dumps(summary,indent=2))
