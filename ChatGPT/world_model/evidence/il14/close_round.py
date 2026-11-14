"""Reconcile the approved comparison using immutable owner and payload records."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,runpy,shutil
D=Path(__file__).resolve().parent;R=D.parents[3];O=D/'checkpoint'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,raw):
    tmp=p.with_name(p.name+'.ilclose.tmp')
    with tmp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(tmp,p)
def save(p,v):
    old=p.read_bytes() if p.exists() else b'';raw=(json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode()
    if b'\r\n' in old:raw=raw.replace(b'\n',b'\r\n')
    write(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+raw)
ctl=read(D/'CONTROL.json');runpy.run_path(str(D/'check_test_scope.py'))
lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json'
rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before=[sha(lp),sha(rp)];assert before==[ctl['ledger_before_sha256'],ctl['retention_before_sha256']] and not O.exists()
j,ret=read(lp),read(rp);fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==1126 and cl['owned_seconds_remaining']==524.3 and cl['new_output_bytes_remaining']==1823906266
assert j['candidate_attempts_used']==19 and j['candidate_attempts_max']==20 and cl['terrain_attempts_remaining']==1
assert cl['comparison_layouts_used_cumulative']==196 and cl['comparison_layouts_remaining']==1 and al['comparison_layouts_cumulative_ceiling']==157
assert ret['new_payload_bytes_since_audit']==1423425991
attp=R/'ChatGPT/world_model/attestations/20261114_il14_local.json';att=read(attp)
assert att['passed'] and att['tests_run']==421 and not att['skips'] and att['full_suite_rerun'] is False
for row in att['files']+att['run_evidence_files']:assert sha(R/row['path'])==row['sha256'],row['path']
assert sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')==ctl['production_manifest_sha256']
v=read(D/'verify_r1/out/VERIFY.json');visual=read(D/'VISUAL_REVIEW.json');render=read(D/'render_r1/out/RENDER.json')
assert v['passed'] and v['candidate_drainage_pass'] and sha(D/'render_r1/out/REVIEW.png')==render['image_sha256']==visual['image_sha256']
owners=[]
for job in ctl['jobs']:
    p=D/(job['id']+'_owner.result.json');value=read(p)
    assert value['accounting']['active_processes']==0 and value['exit_code']==0
    assert not any(x.get('result')==str(p) for x in j['owners']) and sha(R/job['worker'])==job['sha256']
    owners.append(dict(result=str(p),seconds=value['elapsed_seconds'],state=value['state'],exit_code=value['exit_code'],active_processes=0,
        peak_memory_bytes=value['accounting']['reported_peak_job_memory_bytes'],source='codex_inland_l2_comparison'))
    job.update(status=value['state'],elapsed_seconds=value['elapsed_seconds'])
assert len(owners)==4 and ctl['attempts_started']==ctl['render_jobs_started']==ctl['terrain_attempts_authorized']==ctl['layouts_authorized']==1
owned=sum(row['seconds'] for row in owners);advisory=read(D/'ADVISORY_ACCOUNTING.json')['charged_shell_seconds']
total=owned+advisory+ctl['unowned_failed_launch_seconds'];assert total<ctl['reservation_owned_seconds']
remaining=round(ctl['starting_owned_seconds']-total,2)
stamp=datetime.now(timezone.utc).isoformat();wall=(datetime.fromisoformat(stamp)-datetime.fromisoformat(ctl['written_utc'])).total_seconds()
status='L2_INLAND_DRAINAGE_VERIFIED_MORPHOLOGY_'+visual['morphology_status']
ctl.update(status=status,closed_utc=stamp,owned_seconds_charged=owned,advisory_seconds_charged=advisory,
    total_processing_seconds_charged=total,owned_seconds_remaining=remaining,retained_failed_owners=0,
    tests_passed=421,tests_skipped=0,full_suite_rerun=False,new_terrain_attempts=1,completed_terrain_candidates=1,new_layouts=1,source_admissions=0)
save(D/'CONTROL.json',ctl)
candidate=read(D/'candidate_r1_owner.result.json');state=read(D/'candidate_r1/out/REPORT.json')
initial=v['initial_comparison'];cur,old=initial['current'],initial['previous'];next_work=read(D/'NEXT_STEP.json')['next_action']
record=R/'ChatGPT/world_model/INLAND_L2_COMPARISON_2026-11-14.md';assert not record.exists()
rows='\n'.join(f"| {key} | {value['value']:.9f} | {value['bounds'][0]:.9f} to {value['bounds'][1]:.9f} | {'Pass' if value['inside'] else 'Hold'} |" for key,value in state['reference_comparisons'].items())
base=(f'''# Full inland L2 comparison, 14 November 2026

Serves S1 on the path to the50 m Lishan/Palantine test plate. Author: "Continue"
after the exact ib14 proposal. One terrain attempt and one R117 layout were
credited. No processing time or storage was added. The existing v145 selector,
frame, seed, controls, source targets, grades and local bounds were used unchanged.

## Saved result and independent readback

Attempt20 saved all11,864,181 cells in{candidate['elapsed_seconds']:.6f} owned
seconds, with reported peak job memory{candidate['accounting']['reported_peak_job_memory_bytes']:,} bytes.
The22-field journal retains1,186,418,100 raw bytes. Independent readback verifies
every saved field, all292,993 fixed cells, the exact anchor, both witness forests,
all raw receivers and5,318 incoming/4,436 outgoing crossings. Every cell drains,
with zero raw interior sinks/unconnected cells and no final conditioning raises.
Maximum initial displacement is{v['maximum_initial_displacement_m']:.9f} m and
maximum total cut{v['maximum_total_cut_m']:.9f} m, within every local bound.

The verifier checks both explicit bounded_tree_l2 metadata records, original
request identity, reconstructed request errors, intervals and physical drops.
It does not re-solve a full-grid quadratic program or claim exact float32
optimality. The continuous selection and its final rounding remain distinct.

## Improvement and remaining morphology judgment

On the same measurement mask, mean initial displacement changes from
{old['mean_displacement_m']:.9f} to{cur['mean_displacement_m']:.9f} m. Demeaned
variance changes from{old['demeaned_variance_m2']:.9f} to{cur['demeaned_variance_m2']:.9f} m2.
Initial median slope changes from{old['median_slope_deg']:.9f} to{cur['median_slope_deg']:.9f} degrees
on the unchanged complete stencils. RMS includes mean bias and is not labelled
fine-detail retention. Requested initialization remains identical. Realized cut
volume is{100*v['realized_fraction_of_requested_cut_volume']:.4f} percent of the requested volume.

| Final descriptor | Measured | Unchanged reference range | Verdict |
|---|---:|---:|---|
{rows}

The [single review](evidence/il14/render_r1/out/REVIEW.png) was inspected without
a replacement. Morphology status: **{visual['morphology_status']}**.

{visual['assessment']}

This run does not establish novelty, complete sea connection or scientific/full
LP acceptance. The nine held classes/eleven banks, final shoreline, Libera/Kunis
seas and shelf construction remain separate requirements. Palan Sea is the
inland frame's receiving identity and remains distinct from the marine scope.

## Software evidence and next action

The421-test local pass, zero skips, carries forward under all10948 unchanged
pre-run identities and the complete input set. No production code or tests
changed, and no fresh full suite or Linux run is claimed. New evidence workers
are checked by complete saved-output readback. Independent runner preparation
is recorded separately from numerical owner execution. GitHub remains version
control with [local attestation](attestations/20261114_il14_local.json).

{next_work}

The numerical result, measured reference comparison, visual judgment and author
acceptance remain separate. There was one candidate, no automatic terrain retry,
no replacement layout, new source acquisition or admission.
''').encode()
pointer=(f'**14 November - full inland L2 comparison drains; morphology {visual["morphology_status"].lower()}.** '
    f'Attempt20 saves11,864,181 cells in{candidate["elapsed_seconds"]:.2f} owned seconds. All292,993 fixed cells, both witness forests, raw drainage and boundary crossings independently verify; no final raises. '
    f'Initial mean displacement falls from{old["mean_displacement_m"]:.3f} to{cur["mean_displacement_m"]:.3f} m; median slope changes from{old["median_slope_deg"]:.6f} to{cur["median_slope_deg"]:.6f} degrees. '
    f'{sum(x["inside"] for x in state["reference_comparisons"].values())}/4 final reference measures pass unchanged ranges. '
    f'The single inspected layout is recorded in VISUAL_REVIEW.json. Four numerical owners close;421-test zero-skip pass carries under all10948 unchanged inputs/file set. '
    f'{remaining:.2f} processing seconds remain. Attempts20/20; layouts197/allowance157 retain historical40 overrun, none available. '
    'No automatic retry, new source admission or scientific/full LP release. '
    'Record: ChatGPT/world_model/INLAND_L2_COMPARISON_2026-11-14.md.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    write(p,bom+pointer.encode()+nl*2+raw[len(bom):])
def replace(rel,old,new):
    p=R/rel;raw=p.read_bytes();assert raw.count(old.encode())==1,rel;write(p,raw.replace(old.encode(),new.encode()))
replace('README.md','Its analytical fixture improves height error, bias and median slope; real-frame morphology remains unverified. One new inland comparison and review are proposed using existing time/storage.',
    f'The [approved inland comparison](ChatGPT/world_model/INLAND_L2_COMPARISON_2026-11-14.md) now saves all11.86 million cells with exact controls, drainage and local bounds. Initial mean displacement is{cur["mean_displacement_m"]:.3f} m and median slope{cur["median_slope_deg"]:.6f} degrees. {sum(x["inside"] for x in state["reference_comparisons"].values())}/4 final reference measures pass; the single visual judgment is{visual["morphology_status"].lower()}.')
replace('ChatGPT/world_model/attestations/README.md',
    'Current evidence: [14 November ib14 fresh local pass](20261114_ib14_local.json),421 tests with zero skips under all10948 pre-run identities and the complete input set. Six new regressions cover explicit bounded L2 selection, default preservation and stored authority/custody. Independent analytical oracles pass; new real morphology is unverified. The prior ft14 held terrain and fu14/fm14 records remain unchanged.',
    'Current evidence: [14 November il14 carried local pass](20261114_il14_local.json),421 tests with zero skips under all10948 unchanged input identities and the complete file set. No production edit or fresh suite. The one approved v145 inland candidate has independent saved-output and visual records; numerical, morphology and scientific claims remain separate. Prior ib14/ft14/fu14/fm14 records are unchanged.')
O.mkdir()
for i,p in enumerate((lp,rp)):shutil.copy2(p,O/f'before_{i}_{p.name}')
summary=dict(written_utc=stamp,owners_reconciled=4,retained_failed_owners=0,wall_seconds_since_reservation=wall,
    owned_seconds_charged=owned,advisory_seconds_charged=advisory,total_processing_seconds_charged=total,remaining_seconds=remaining,
    carried_tests_passed=421,skips=0,full_suite_rerun=False,local_attestation=attp.relative_to(R).as_posix(),local_attestation_sha256=sha(attp),
    new_terrain_attempts=1,completed_terrain_candidates=1,new_layouts=1,source_admissions=0,newly_qualified_banks=0,
    drainage_verified=True,morphology_status=visual['morphology_status'],full_lp_plate_held=True,production_manifest_unchanged=True,reclaimed_bytes=0,next=next_work)
write(record,base)
paths={p for p in D.rglob('*') if p.is_file()}|{record,attp,R/'README.md',R/'ChatGPT/world_model/attestations/README.md'}|{R/x for x in docs}
entries=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(paths)]
ip,sp=O/'RETENTION.json',O/'CHECKPOINT.json';charge=size=0;capacity=cl['new_output_bytes_remaining']
for _ in range(16):
    tail=(f'\n## Closed resources\n\nCharged **{total:.9f} processing seconds** ({owned:.9f} owned plus{advisory:.3f} reported runner preparation seconds) and **{charge:,} bytes**. '
        f'Remaining: **{remaining:.2f} seconds and {capacity-charge:,} bytes**. Attempts20/20; layouts197/allowance157 retain the historical40 overrun, none available. '
        f'No new resource credit, deletion or move. Wall-clock since approval: {wall:.3f} seconds. Files inventoried: {len(entries)+2}.\n')
    write(record,base+tail.encode());row=next(v for v in entries if v['path']==record.relative_to(R).as_posix());row.update(bytes=record.stat().st_size,sha256=sha(record))
    summary.update(new_payload_bytes=charge,remaining_output_bytes=capacity-charge)
    raw=(json.dumps(summary,indent=2)+'\n').encode();payload=sum(v['bytes'] for v in entries)+len(raw)+size
    save(ip,dict(written_utc=stamp,files=entries+[dict(path=sp.relative_to(R).as_posix(),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())],inventory_bytes=size,new_payload_bytes=payload,active_owners_uncharged=[]))
    actual=ip.stat().st_size
    if actual==size and payload==charge:break
    size=actual;charge=sum(v['bytes'] for v in entries)+len(raw)+actual
else:raise AssertionError('Inventory did not stabilize')
write(sp,raw);assert 0<charge<ctl['reservation_output_bytes'] and capacity-charge>0
j['owners'].extend(owners);j['new_owned_seconds']+=owned;j['unowned_failed_launch_seconds']+=ctl['unowned_failed_launch_seconds']
j['non_owner_advisory_seconds_charged']=j.get('non_owner_advisory_seconds_charged',0)+advisory
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds']+j.get('non_owner_advisory_seconds_charged',0)
j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp['charged_seconds_this_cycle']+=total;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+total,2);cl['owned_seconds_remaining']=remaining
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+total,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-total,2)
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge
cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['candidate_attempts_used']=20;cl['terrain_attempts_used_cumulative']=20;cl['terrain_attempts_remaining']=0
cl['comparison_layouts_used_cumulative']=197;cl['comparison_layouts_remaining']=0
cl['layout_note']+=' | il14: one approved L2 inland candidate and one inspected review; historical40 overrun unchanged.'
j['inland_l2_comparison_20261114']=dict(record=str(record),checkpoint=str(sp),inventory=str(ip),attestation=str(attp),next=next_work)
j['qualification_round_20261110']['next']=next_work;j['status']=fp['status']=status;j['written_utc']=stamp
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes'] and [sha(lp),sha(rp)]==before
save(lp,j);ret['new_payload_bytes_since_audit']+=charge;ret.update(current_free_disk_bytes=free,written_utc=stamp)
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp,included_in_audit_closing_baseline=False));save(rp,ret)
print(json.dumps(summary,indent=2))
