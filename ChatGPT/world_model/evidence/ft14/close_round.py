"""Close the saved retry with the established immutable receipt/inventory protocol."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,runpy,shutil
D=Path(__file__).resolve().parent;R=D.parents[3];O=D/'checkpoint'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,raw):
    tmp=p.with_name(p.name+'.ftclose.tmp')
    with tmp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(tmp,p)
def save(p,v):
    old=p.read_bytes() if p.exists() else b'';raw=(json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode()
    if b'\r\n' in old:raw=raw.replace(b'\n',b'\r\n')
    write(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+raw)
ctl=read(D/'CONTROL.json');runpy.run_path(str(D/'check_test_scope.py'))
lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json';rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before=[sha(lp),sha(rp)];assert before==[ctl['ledger_before_sha256'],ctl['retention_before_sha256']] and not O.exists()
j,ret=read(lp),read(rp);fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==1111 and cl['owned_seconds_remaining']==1100.44 and cl['new_output_bytes_remaining']==3032133718
assert j['candidate_attempts_used']==18 and j['candidate_attempts_max']==19 and cl['terrain_attempts_remaining']==1
assert cl['comparison_layouts_used_cumulative']==195 and cl['comparison_layouts_remaining']==1 and al['comparison_layouts_cumulative_ceiling']==156
assert ret['new_payload_bytes_since_audit']==215198539
attp=R/'ChatGPT/world_model/attestations/20261114_ft14_local.json';att=read(attp)
assert att['passed'] and att['tests_run']==415 and not att['skips'] and att['full_suite_rerun'] is False
for row in att['files']+att['run_evidence_files']:assert sha(R/row['path'])==row['sha256'],row['path']
assert sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')==ctl['production_manifest_sha256']
v=read(D/'verify_r2/out/VERIFY.json');visual=read(D/'VISUAL_REVIEW.json');render=read(D/'render_r1/out/RENDER.json')
assert v['passed'] and v['candidate_drainage_pass'] and not v['all_reference_ranges_met'] and visual['morphology_status']=='HELD'
assert sha(D/'render_r1/out/REVIEW.png')==render['image_sha256']==visual['image_sha256']
owners=[]
for p in sorted(D.glob('*_owner.result.json')):
    value=read(p);assert value['accounting']['active_processes']==0 and value['exit_code']==(1 if p.name=='verify_r1_owner.result.json' else 0)
    assert not any(x.get('result')==str(p) for x in j['owners'])
    owners.append(dict(result=str(p),seconds=value['elapsed_seconds'],state=value['state'],exit_code=value['exit_code'],active_processes=0,
        peak_memory_bytes=value['accounting']['reported_peak_job_memory_bytes'],source='codex_full_frame_requested_retry'))
assert len(owners)==len(ctl['jobs'])==8 and ctl['unowned_failed_launch_seconds']==2.0917335
assert ctl['attempts_started']==ctl['render_jobs_started']==ctl['terrain_attempts_authorized']==ctl['layouts_authorized']==1
owned=sum(row['seconds'] for row in owners);total=owned+ctl['unowned_failed_launch_seconds'];assert total<ctl['reservation_owned_seconds']
remaining=round(ctl['starting_owned_seconds']-total,2);assert remaining>read(D/'NEXT_STEP.json')['planning_seconds']
stamp=datetime.now(timezone.utc).isoformat();wall=(datetime.fromisoformat(stamp)-datetime.fromisoformat(ctl['written_utc'])).total_seconds()
for job in ctl['jobs']:
    value=read(D/(job['id']+'_owner.result.json'));assert sha(R/job['worker'])==job['sha256']
    job.update(status=value['state'],elapsed_seconds=value['elapsed_seconds'])
status='REAL_FRAME_DRAINAGE_VERIFIED_MORPHOLOGY_HELD'
ctl.update(status=status,closed_utc=stamp,owned_seconds_charged=owned,total_processing_seconds_charged=total,
    owned_seconds_remaining=remaining,retained_failed_owners=1,administrative_failed_launches=1,tests_passed=415,tests_skipped=0,
    full_suite_rerun=False,new_terrain_attempts=1,completed_terrain_candidates=1,new_layouts=1,unused_layouts=0,source_admissions=0)
save(D/'CONTROL.json',ctl)
next_work='Use the retained-stage diagnosis to build a small analytical low-gradient fixture separating request-error coupling from witness propagation. Existing resources suffice; no new terrain attempt, layout, source acquisition or range change. Full LP stays held.'
record=R/'ChatGPT/world_model/FULL_FRAME_DRAINAGE_RETRY_2026-11-14.md';base=record.read_bytes()
details='''

## Saved result and independent checks

Attempt19 completed in323.316156 seconds, peak5,070,622,720 bytes. The journal
retains1,186,418,100 raw bytes across22 fields. Independent readback verifies all
11,864,181 cells,292,993 fixed controls,5,318 incoming and4,436 outgoing crossings.
Both11,859,745-edge witness forests strictly descend to ports; every raw receiver
is independently recomputed. Zero interior sinks, zero unconnected cells and
zero final conditioning raises. Maximum initial displacement30.131317 m and
maximum total cut16.572220 m satisfy every local bound.

The first verifier stopped on a strict report count. A retained discriminating
check finds73,174 initial and292,250 final classifications differing only at
threshold equality because hypot was evaluated in metres rather than kilometres
before conversion. Relative length difference is at most2.03e-16. The versioned
verifier reproduces the report's unit order for that count alone and preserves
all independent geometry, physical-drop and descent assertions. It passes in
32.777560 owned seconds. The original failed worker and traceback remain.

The import-only check passes in the existing numerical environment. Its job name
mistakenly matched the layout counter, causing one pre-owner rendering refusal.
The counter was reconciled against zero images, without adding allowance, and
2.0917335 seconds were charged. The one actual layout then completed in7.520587
seconds and was inspected. The renderer differs from its preparation only in the
path to the versioned verifier result. No replacement image was made.

## Morphology hold and localized next defect

The [single review](evidence/ft14/render_r1/out/REVIEW.png) shows long parallel
diagonal channels across broad regions, stepped valley sides and smooth interiors.
The recipe is held. Only the90th-percentile slope meets its unchanged reference
range. Median slope is0.647248 degrees against1.085242-3.507171;1 km relief is
18.243866 m against18.784897-54; Hurst is0.417458 against0.421064-0.729895.
Only65.5211 percent of requested cut volume survives. No range is widened and no
scientific or author acceptance is claimed. The saved image's unreviewed label
describes its pre-inspection state; VISUAL_REVIEW.json records the subsequent hold.

Read-only stage analysis localizes substantial flattening to initialization:
median slope is already0.003058 degrees and1 km relief9.578493 m before dissection.
Across11,294,160 complete-support cells, mean initial displacement is+19.375002 m,
while requested mean displacement is+0.014198 m. About40.04 percent of requested
initial heights fall outside their closed intervals. Initial and final witness
directions agree with the baseline on62.86 and55.92 percent of these cells;
final raw direction agreement is32.02 percent. This does not by itself prove a
unique cause: the parent has a strong southeast slope and several constraints
interact. It identifies the next discriminating analytical test, before another
real attempt. The reported1.2695 perturbation RMS ratio includes the mean shift
and must not be presented as retained fine-detail variance.

The current415-test local pass is carried forward after all10,945 identities and
the complete input set match. No production source changed and no fresh suite is
claimed. The [attestation](attestations/20261114_ft14_local.json) distinguishes this
software evidence from the verified drainage and held morphology. No new bank,
shoreline, marine terrain, novelty calibration or full LP release follows.
'''
base+=details.encode()
pointer=('**14 November - full inland frame drains; morphology held.** Attempt19 saves all11,864,181 cells in323.316156 seconds, peak5,070,622,720 bytes. '
    'Independent readback verifies22 fields,292,993 fixed cells, all5,318 incoming/4,436 outgoing crossings and both11,859,745-edge forests. '
    'Zero raw sinks/unconnected cells and no final conditioning raises; maximum cut16.572220 m. '
    'The single inspected review shows parallel diagonal channels/stepped sides; three of four reference measures fail. '
    'Saved-stage analysis finds flattening already in initialization: median slope0.003058 degrees and mean displacement+19.375 m. '
    'Do not treat RMS including this bias as fine-detail retention. One verifier count-roundoff failure and one pre-owner layout-counter refusal are retained/charged; corrected readback passes. '
    'Eight owners closed. The415-test zero-skip pass carries forward with all10,945 identities/file set unchanged; no production edit or fresh suite. '
    f'{remaining:.2f} processing seconds remain. Attempts19/19; layouts196/allowance156 retain historical40 overrun, none available. '
    'Next analytical diagnosis fits existing resources and needs no new attempt/layout. Full LP, missing banks and marine/final-shore holds remain. '
    'Record: ChatGPT/world_model/FULL_FRAME_DRAINAGE_RETRY_2026-11-14.md.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    write(p,bom+pointer.encode()+nl*2+raw[len(bom):])
def replace(rel,old,new):
    p=R/rel;raw=p.read_bytes();assert raw.count(old.encode())==1,rel;write(p,raw.replace(old.encode(),new.encode()))
replace('README.md','One new terrain attempt is proposed using existing time/storage and the unused layout. Whole-producer and scientific readiness remain unproved.',
    'The approved [retry](ChatGPT/world_model/FULL_FRAME_DRAINAGE_RETRY_2026-11-14.md) now saves and independently drains all11.86 million cells, preserves every fixed control and respects local bounds without final raises. Whole-producer time is323.32 seconds at5.07 GB peak. Its single review remains held for parallel diagonal channels and three failed reference measures. Saved-stage analysis localizes flattening to initialization; a small analytical diagnosis is next, with no new real attempt or layout. Scientific and full-plate readiness remain unproved.')
replace('ChatGPT/world_model/attestations/README.md',
    'Current evidence: [14 November fu14 complete local pass](20261114_fu14_local.json), 415 tests with zero skips on the repaired scope propagation. Exact pre-run bytes/file set match; tests precede the verified source commit. The real attempt failed before checkpoint on the now-repaired inner guard; no retry or layout was run. Earlier fm14 partial evidence remains unchanged.',
    'Current evidence: [14 November ft14 carried local pass](20261114_ft14_local.json),415 tests with zero skips under all10,945 unchanged identities and the complete input set. No fresh suite or production edit. The approved retry saves independently verified drainage and fixed controls, while morphology remains held. The prior fu14 failure/repair and fm14 partial evidence remain unchanged.')
O.mkdir()
for i,p in enumerate((lp,rp)):shutil.copy2(p,O/f'before_{i}_{p.name}')
summary=dict(written_utc=stamp,owners_reconciled=8,retained_failed_owners=1,administrative_failed_launches=1,
    wall_seconds_since_reservation=wall,owned_seconds_charged=owned,total_processing_seconds_charged=total,remaining_seconds=remaining,
    carried_tests_passed=415,skips=0,full_suite_rerun=False,local_attestation=attp.relative_to(R).as_posix(),local_attestation_sha256=sha(attp),
    new_terrain_attempts=1,completed_terrain_candidates=1,new_layouts=1,unused_approved_layouts=0,source_admissions=0,newly_qualified_banks=0,
    drainage_verified=True,morphology_held=True,full_lp_plate_held=True,production_manifest_unchanged=True,reclaimed_bytes=0,next=next_work)
paths={p for p in D.rglob('*') if p.is_file()}|{record,attp,R/'README.md',R/'ChatGPT/world_model/attestations/README.md'}|{R/x for x in docs}
entries=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(paths)]
ip,sp=O/'RETENTION.json',O/'CHECKPOINT.json';charge=size=0;capacity=cl['new_output_bytes_remaining']
for _ in range(16):
    tail=(f'\n\n## Closed resources\n\nEight owners closed, one retained verifier failure and one administrative refusal. '
        f'Charged **{total:.9f} processing seconds** ({owned:.9f} owned plus2.0917335 pre-owner) and **{charge:,} bytes**. '
        f'Remaining: **{remaining:.2f} seconds and {capacity-charge:,} bytes**. '
        'Attempts19/19; layouts196/allowance156 preserve the historical40 overrun, none available. No deletion/move. '
        'The next bounded analytical diagnosis uses existing resources; no new resource approval is needed for it. '
        'A later real candidate or review would need its own allowance.\n\n'
        f'Wall-clock since approval: {wall:.3f} seconds. Files inventoried: {len(entries)+2}. '
        'Product value: full-frame bounded drainage is now verified; saved stages and the single review expose initialization flattening as the next defect.\n')
    write(record,base+tail.encode());row=next(row for row in entries if row['path']==record.relative_to(R).as_posix());row.update(bytes=record.stat().st_size,sha256=sha(record))
    summary.update(new_payload_bytes=charge,remaining_output_bytes=capacity-charge)
    raw=(json.dumps(summary,indent=2)+'\n').encode();payload=sum(row['bytes'] for row in entries)+len(raw)+size
    save(ip,dict(written_utc=stamp,files=entries+[dict(path=sp.relative_to(R).as_posix(),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())],inventory_bytes=size,new_payload_bytes=payload,active_owners_uncharged=[]))
    actual=ip.stat().st_size
    if actual==size and payload==charge:break
    size=actual;charge=sum(row['bytes'] for row in entries)+len(raw)+actual
else:raise AssertionError('Inventory did not stabilize')
write(sp,raw);assert 0<charge<ctl['reservation_output_bytes'] and capacity-charge>50000000
j['owners'].extend(owners);j['new_owned_seconds']+=owned;j['unowned_failed_launch_seconds']+=ctl['unowned_failed_launch_seconds']
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds']+j.get('non_owner_advisory_seconds_charged',0)
j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp['charged_seconds_this_cycle']+=total;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+total,2);cl['owned_seconds_remaining']=remaining
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+total,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-total,2)
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge
cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['candidate_attempts_used']=19;cl['terrain_attempts_used_cumulative']=19;cl['terrain_attempts_remaining']=0
cl['comparison_layouts_used_cumulative']=196;cl['comparison_layouts_remaining']=0
cl['layout_note']+=' | ft14: attempt19 saved and verified; one inspected review holds morphology. Import-only counter reconciled against zero images before actual render; refusal charged. Historical40 overrun unchanged.'
j['full_frame_requested_retry_20261114']=dict(record=str(record),checkpoint=str(sp),inventory=str(ip),attestation=str(attp),next=next_work)
j['qualification_round_20261110']['next']=next_work;j['status']=fp['status']=status;j['written_utc']=stamp
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes'] and [sha(lp),sha(rp)]==before
save(lp,j);ret['new_payload_bytes_since_audit']+=charge;ret.update(current_free_disk_bytes=free,written_utc=stamp)
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp,included_in_audit_closing_baseline=False));save(rp,ret)
print(json.dumps(summary,indent=2))
