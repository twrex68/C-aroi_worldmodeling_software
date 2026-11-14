"""Close with the existing owner, ledger and fixed-point retention protocol.

REUSE CHECK: fi13/br14 closure supplies immutable receipts, pre-write identity
checks and conservative inventory accounting. No new resource framework,
terrain, source admission, deletion or extra allowance is introduced.
"""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil
D=Path(__file__).resolve().parent;R=D.parents[3];O=D/'checkpoint'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,raw):
    tmp=p.with_name(p.name+'.rpclose.tmp')
    with tmp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(tmp,p)
def save(p,v):
    old=p.read_bytes() if p.exists() else b'';raw=(json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode()
    if b'\r\n' in old:raw=raw.replace(b'\n',b'\r\n')
    write(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+raw)
ctl=read(D/'CONTROL.json')
lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json'
rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before=[sha(lp),sha(rp)]
assert before==[ctl['ledger_before_sha256'],ctl['retention_before_sha256']] and not O.exists()
j,ret=read(lp),read(rp);fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==1081 and cl['owned_seconds_remaining']==286.45 and cl['new_output_bytes_remaining']==3087650077
assert j['candidate_attempts_used']==j['candidate_attempts_max']==16
assert cl['comparison_layouts_used_cumulative']==194 and al['comparison_layouts_cumulative_ceiling']==154 and cl['comparison_layouts_remaining']==0
assert ret['new_payload_bytes_since_audit']==159682180
attp=R/'ChatGPT/world_model/attestations/20261114_rp14_local.json';att=read(attp)
assert att['passed'] and att['tests_run']==410 and att['full_suite_rerun'] and not att['skips']
for f in att['files']:assert sha(R/f['path'])==f['sha256'],f['path']
for f in read(D/'TEST_INPUTS_BEFORE.json')['files']:assert sha(R/f['path'])==f['sha256'],f['path']
review=read(D/'SCIENTIFIC_REVIEW.json')
for f in review['files']:assert sha(R/f['path'])==f['sha256'],f['path']
assert sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')==ctl['production_manifest_sha256']
owners=[]
for p in sorted(D.glob('*_owner.result.json')):
    v=read(p);assert v['accounting']['active_processes']==0 and v['exit_code']==0
    assert not any(x.get('result')==str(p) for x in j['owners'])
    owners.append(dict(result=str(p),seconds=v['elapsed_seconds'],state=v['state'],exit_code=v['exit_code'],active_processes=0,
        peak_memory_bytes=v['accounting']['reported_peak_job_memory_bytes'],source='codex_requested_path_repair'))
assert len(owners)==len(ctl['jobs'])==6 and ctl['unowned_failed_launch_seconds']==0
owned=sum(x['seconds'] for x in owners);total=owned;assert total<ctl['reservation_owned_seconds']
remaining=round(ctl['starting_owned_seconds']-total,2);assert remaining>=90
stamp=datetime.now(timezone.utc).isoformat();wall=(datetime.fromisoformat(stamp)-datetime.fromisoformat(ctl['written_utc'])).total_seconds()
for job in ctl['jobs']:
    v=read(D/(job['id']+'_owner.result.json'));assert sha(R/job['worker'])==job['sha256']
    job.update(status=v['state'],elapsed_seconds=v['elapsed_seconds'])
status='REQUESTED_PATH_REPAIR_VERIFIED_COMPONENT_REVIEW_PROPOSED'
ctl.update(status=status,closed_utc=stamp,owned_seconds_charged=owned,total_processing_seconds_charged=total,
    owned_seconds_remaining=remaining,new_layouts=0,new_terrain_attempts=0,tests_passed=410,tests_skipped=0,
    full_suite_rerun=True,retained_failed_owners=0,source_admissions=0)
save(D/'CONTROL.json',ctl)
next_work='Pending one terrain attempt and one R117 layout for the exact prepared v143 component comparison; 90 seconds and 100 MB from existing resources, no added seconds/storage. No automatic retry/replacement. Full LP and missing reference banks remain held.'
record=R/'ChatGPT/world_model/REQUESTED_DRAINAGE_PATHS_2026-11-14.md'
base=record.read_bytes().split(b'\nWall-clock: pending')[0]
assert hashlib.sha256(base).hexdigest()==review['scientific_record_prefix_sha256']
pointer=('**14 November - requested drainage paths integrated; saved morphology review pending.** '
    'Plains v143 removes compulsory incidental baseline directions in the existing opt-in component route. A feasible transverse request is preserved exactly; old projection changes the identical field by more than one metre. '
    'Independent path relaxation verifies the interval flood. All 15,851 analytical cells drain with 501 fixed controls preserved; each stage has 15,720 independently checked witness edges. '
    'Initialization uses 392 edges uphill in the baseline and carving uses 45 uphill in its origin, within actual local bounds. Initial displacement stays within10 m and total cut within4 m, no final raises. '
    'Requested perturbation RMS retention98.9074 percent; maximum requested-cut relaxation3.236298 m, fixture only. Separate stage forests are retained. Historical defaults and full-size hold remain. '
    'Fresh local suite410 tests, zero skips, 109.87 suite seconds; all10,942 inputs and file set match. Six owners closed without failure. '
    f'{remaining:.2f} owned seconds remain. Attempts16/16; layouts194/allowance154 retain historical40 overrun, none available. '
    'Next exact proposal requests one terrain attempt and one review layout using90 seconds and100 MB from existing resources; no added compute/storage, pending and uncredited. '
    'Death Valley and manifestv6 unchanged; no saved terrain, source admission or new bank. Record: ChatGPT/world_model/REQUESTED_DRAINAGE_PATHS_2026-11-14.md.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    write(p,bom+pointer.encode()+nl*2+raw[len(bom):])
O.mkdir()
for i,p in enumerate((lp,rp)):shutil.copy2(p,O/f'before_{i}_{p.name}')
summary=dict(written_utc=stamp,owners_reconciled=6,retained_failed_owners=0,administrative_failed_launches=0,
    wall_seconds_since_reservation=wall,owned_seconds_charged=owned,total_processing_seconds_charged=total,
    remaining_seconds=remaining,tests_passed=410,skips=0,full_suite_rerun=True,
    local_attestation=attp.relative_to(R).as_posix(),local_attestation_sha256=sha(attp),new_layouts=0,new_terrain_attempts=0,
    source_admissions=0,newly_qualified_banks=0,production_manifest_unchanged=True,full_lp_plate_held=True,
    prior_retention_audit_preserved=True,reclaimed_bytes=0,next=next_work)
source_paths=['ChatGPT/world_model/drainage_contracts.py','ChatGPT/world_model/district_carver.py',
    'ChatGPT/world_model/tests/test_witness_construction.py','ChatGPT/world_model/tests/test_requested_construction.py',
    'v3_new_world/modeling/scripts/l3_plains_stage_v143.py','v3_new_world/modeling/scripts/_s12_patchers/make_plains_stage_v143.py',
    'ChatGPT/world_model/TESTING.md']
paths={p for p in D.rglob('*') if p.is_file()}|{record,attp,R/'README.md',R/'ChatGPT/world_model/attestations/README.md'}|{R/x for x in docs+source_paths}
entries=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(paths)]
ip,sp=O/'RETENTION.json',O/'CHECKPOINT.json';charge=size=0;capacity=cl['new_output_bytes_remaining']
for _ in range(16):
    tail=(f'\n## Closed validation and resources\n\nAll six owners closed successfully. Total processing: **{total:.9f} seconds**; '
        f'**{remaining:.2f} seconds and {capacity-charge:,} output bytes remain**. '
        '410 local tests pass with zero skips; all 10,942 input identities and file set match. No hosted run, terrain attempt, layout or source admission. '
        'The one-attempt/one-layout proposal is pending and uncredited; it requests no extra seconds/storage. Attempts16/16; layouts194/allowance154 preserve the historical40 overrun. No files deleted or moved.\n\n'
        f'Wall-clock since reservation: {wall:.3f} seconds.\n'
        f'Compute and disk consumed: {owned:.9f} owned seconds; {charge:,} conservatively inventoried bytes.\n'
        f'Files inventoried: {len(entries)+2}.\n'
        'Product value: removes the demonstrated compulsory-direction defect while retaining drainage/control/bound guarantees; the next single comparison can judge morphology before any full-size proposal.\n')
    write(record,base+tail.encode());row=next(v for v in entries if v['path']==record.relative_to(R).as_posix());row.update(bytes=record.stat().st_size,sha256=sha(record))
    summary.update(new_payload_bytes=charge,remaining_output_bytes=capacity-charge)
    raw=(json.dumps(summary,indent=2)+'\n').encode();payload=sum(v['bytes'] for v in entries)+len(raw)+size
    save(ip,dict(written_utc=stamp,files=entries+[dict(path=sp.relative_to(R).as_posix(),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())],
        inventory_bytes=size,new_payload_bytes=payload,active_owners_uncharged=[]))
    actual=ip.stat().st_size
    if actual==size and payload==charge:break
    size=actual;charge=sum(v['bytes'] for v in entries)+len(raw)+actual
else:raise AssertionError('Inventory did not stabilize')
write(sp,raw);assert 0<charge<ctl['reservation_output_bytes'] and charge<capacity
j['owners'].extend(owners);j['new_owned_seconds']+=owned
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds']+j.get('non_owner_advisory_seconds_charged',0)
j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp['charged_seconds_this_cycle']+=total;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+total,2);cl['owned_seconds_remaining']=remaining
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+total,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-total,2)
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge
cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['requested_path_repair_20261114']=dict(record=str(record),checkpoint=str(sp),inventory=str(ip),attestation=str(attp),next=next_work)
j['qualification_round_20261110']['next']=next_work;j['status']=fp['status']=status;j['written_utc']=stamp
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes'] and [sha(lp),sha(rp)]==before;save(lp,j)
ret['new_payload_bytes_since_audit']+=charge;ret.update(current_free_disk_bytes=free,written_utc=stamp)
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,
    written_utc=stamp,included_in_audit_closing_baseline=False));save(rp,ret)
print(json.dumps(summary,indent=2))
