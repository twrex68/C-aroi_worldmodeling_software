"""Close fresh scoped-integration validation and memory checks with the existing ledger protocol.

REUSE CHECK: rr14 closure, with no new attempt/layout or resource credit.
Retains exact owner receipts, source identities and conservative inventory.
"""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, os, shutil
D=Path(__file__).resolve().parent; R=D.parents[3]; O=D/'checkpoint'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def write(p,raw):
    tmp=p.with_name(p.name+'.svclose.tmp')
    with tmp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(tmp,p)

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
j,ret=read(lp),read(rp)
fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==1095 and cl['owned_seconds_remaining']==201.85 and cl['new_output_bytes_remaining']==3058216303
assert cl['comparison_layouts_used_cumulative']==195 and cl['comparison_layouts_remaining']==0
assert j['candidate_attempts_used']==j['candidate_attempts_max']==17 and cl['terrain_attempts_remaining']==0
assert al['comparison_layouts_cumulative_ceiling']==155 and ret['new_payload_bytes_since_audit']==189115954
attp=R/'ChatGPT/world_model/attestations/20261114_sv14_local.json';att=read(attp)
assert att['passed'] and att['tests_run']==413 and att['full_suite_rerun'] and not att['evidence_only_carry_forward']
for f in att['files']:assert sha(R/f['path'])==f['sha256'],f['path']
for f in read(R/'ChatGPT/world_model/evidence/sv14/TEST_INPUTS_BEFORE.json')['files']:
    assert sha(R/f['path'])==f['sha256'],f['path']
assert sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')==ctl['production_manifest_sha256']
owners=[]
for p in sorted(D.glob('*_owner.result.json')):
    v=read(p);assert v['accounting']['active_processes']==0 and v['exit_code']==0
    assert not any(x.get('result')==str(p) for x in j['owners'])
    owners.append(dict(result=str(p),seconds=v['elapsed_seconds'],state=v['state'],exit_code=v['exit_code'],
        active_processes=0,peak_memory_bytes=v['accounting']['reported_peak_job_memory_bytes'],source='codex_scoped_validation_memory'))
assert len(owners)==len(ctl['jobs'])==3 and ctl['unowned_failed_launch_seconds']==0
assert ctl['terrain_attempts_authorized']==ctl['layouts_authorized']==0
owned=sum(x['seconds'] for x in owners);total=owned
assert total<ctl['reservation_owned_seconds']
remaining=round(ctl['starting_owned_seconds']-total,2);assert remaining>=0
stamp=datetime.now(timezone.utc).isoformat()
wall=(datetime.fromisoformat(stamp)-datetime.fromisoformat(ctl['written_utc'])).total_seconds()
for job in ctl['jobs']:
    v=read(D/(job['id']+'_owner.result.json'));assert sha(R/job['worker'])==job['sha256']
    job.update(status=v['state'],elapsed_seconds=v['elapsed_seconds'])
status='SCOPED_INTEGRATION_TESTED_MEMORY_CENSUS_COMPLETE_FULL_SIZE_HELD'
ctl.update(status=status,closed_utc=stamp,owned_seconds_charged=owned,total_processing_seconds_charged=total,
    owned_seconds_remaining=remaining,new_layouts=0,new_terrain_attempts=0,tests_passed=413,
    tests_skipped=0,full_suite_rerun=True,retained_failed_owners=0,prior_si14_timeouts_preserved=2,source_admissions=0,
    prior_rr14_component_acceptance_preserved=True)
save(D/'CONTROL.json',ctl)
next_work=('Complete the explicit v141 helper binding and mutation-refusal regression, then measure full-size native workspace/runtime '
    'before any new real-unit profile release. Current full test snapshot binds the helper; per-profile closure remains incomplete. '
    'Maintain reference-bank and scientific gates. No new terrain, layout or resource request for this completed validation pass.')
record=R/'ChatGPT/world_model/SCOPED_INTEGRATION_VALIDATION_2026-11-14.md'
base=record.read_bytes().split(b'\nWall-clock: pending')[0]
pointer=('**14 November - scoped integration passes413 local tests; memory overlap measured.** '
    'The unchanged v144/real-unit v2 integration passes the complete Windows suite with zero skips, including three new regressions. '
    'All10,945 input identities and file set match; si14 timeouts remain retained. Stored22-field publication/resume and full-size refusal verify on temporary fixtures. '
    'Both analytical memory probes drain all14,641 cells and preserve controls/cut bounds. The stronger fixture exercises32 search iterations in each stage. '
    'Visible flood callers plus named native arrays project to4,950,462,216 bytes on the inland frame, not a full-size RSS measurement or complete memory bound. '
    'All three owners close successfully. The called v141 helper is bound by the full test snapshot but must be explicitly added to the v2 profile code list, with mutation-refusal coverage, before full-size release. '
    'Native-workspace/runtime and scientific qualification remain open; full-size construction stays held. '
    f'{remaining:.2f} owned seconds remain. Attempts17/17; layouts195/allowance155 preserve the historical40 overrun, none available. '
    'The approved200 seconds were credited once; no extra allowance, saved terrain, layout or admission. No additional resource request for this completed pass. '
    'Record: ChatGPT/world_model/SCOPED_INTEGRATION_VALIDATION_2026-11-14.md.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b''
    nl=b'\r\n' if b'\r\n' in raw else b'\n'
    write(p,bom+pointer.encode()+nl*2+raw[len(bom):])
O.mkdir()
for i,p in enumerate((lp,rp)):shutil.copy2(p,O/f'before_{i}_{p.name}')
summary=dict(written_utc=stamp,owners_reconciled=3,retained_failed_owners=0,prior_si14_timeouts_preserved=2,administrative_failed_launches=0,
    wall_seconds_since_reservation=wall,owned_seconds_charged=owned,unowned_failed_launch_seconds=0,
    total_processing_seconds_charged=total,remaining_seconds=remaining,fresh_tests_passed=413,skips=0,full_suite_rerun=True,
    local_attestation=attp.relative_to(R).as_posix(),local_attestation_sha256=sha(attp),new_layouts=0,new_terrain_attempts=0,
    source_admissions=0,newly_qualified_banks=0,production_manifest_unchanged=True,full_lp_plate_held=True,
    prior_rr14_component_acceptance_preserved=True,prior_retention_audit_preserved=True,reclaimed_bytes=0,next=next_work)
paths={p for p in D.rglob('*') if p.is_file()}|{record,attp,R/'README.md',R/'ChatGPT/world_model/attestations/README.md',R/'ChatGPT/world_model/TESTING.md'}|{R/x for x in docs}
entries=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(paths)]
ip,sp=O/'RETENTION.json',O/'CHECKPOINT.json';charge=size=0;capacity=cl['new_output_bytes_remaining']
for _ in range(16):
    tail=(f'\n## Closed validation and resources\n\nAll three owners closed successfully. Total processing: **{total:.9f} seconds**; '
        f'**{remaining:.2f} seconds and {capacity-charge:,} output bytes remain**. '
        'The fresh413-test local suite passes with zero skips; all10,945 input identities and file set match. Earlier timeouts retained, no hosted run. '
        'No new saved terrain, layout, acquisition or bank admission. Attempts17/17; layouts195/allowance155 preserve the historical40 overrun. '
        'No additional resource allowance requested. No files deleted or moved.\n\n'
        f'Wall-clock since reservation: {wall:.3f} seconds.\n'
        f'Compute and disk consumed: {owned:.9f} owned seconds; {charge:,} conservatively inventoried bytes.\n'
        f'Files inventoried: {len(entries)+2}.\n'
        'Product value: scoped requested-path integration and stored-stage custody pass the complete suite; measured search overlap informs the remaining full-size memory plan.\n')
    write(record,base+tail.encode())
    row=next(v for v in entries if v['path']==record.relative_to(R).as_posix())
    row.update(bytes=record.stat().st_size,sha256=sha(record))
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
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+total,2)
cl['owned_seconds_remaining']=remaining
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+total,2)
al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-total,2)
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge
cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
cl['layout_note']+=' | sv14: scoped integration tests and two analytical memory probes pass; no new attempt or layout. Accepted rr14 judgment and historical40 overrun unchanged.'
j['scoped_validation_memory_20261114']=dict(record=str(record),approval=str(D/'APPROVAL.json'),checkpoint=str(sp),
    inventory=str(ip),attestation=str(attp),next=next_work)
j['qualification_round_20261110']['next']=next_work;j['status']=fp['status']=status;j['written_utc']=stamp
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes'] and [sha(lp),sha(rp)]==before
save(lp,j)
ret['new_payload_bytes_since_audit']+=charge;ret.update(current_free_disk_bytes=free,written_utc=stamp)
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,
    written_utc=stamp,included_in_audit_closing_baseline=False));save(rp,ret)
print(json.dumps(summary,indent=2))
