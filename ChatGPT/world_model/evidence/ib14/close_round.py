"""Close seven owned repair/check jobs through the established inventory protocol."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,runpy,shutil
D=Path(__file__).resolve().parent;R=D.parents[3];O=D/'checkpoint'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,raw):
    tmp=p.with_name(p.name+'.ibclose.tmp')
    with tmp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(tmp,p)
def save(p,v):
    old=p.read_bytes() if p.exists() else b'';raw=(json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode()
    if b'\r\n' in old:raw=raw.replace(b'\n',b'\r\n')
    write(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+raw)
runpy.run_path(str(D/'check_test_scope.py'));ctl=read(D/'CONTROL.json')
lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json'
rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before=[sha(lp),sha(rp)];assert before==[ctl['ledger_before_sha256'],ctl['retention_before_sha256']] and not O.exists()
j,ret=read(lp),read(rp);fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==1119 and cl['owned_seconds_remaining']==717.98 and cl['new_output_bytes_remaining']==1834444957
assert j['candidate_attempts_used']==j['candidate_attempts_max']==19 and cl['terrain_attempts_remaining']==0
assert cl['comparison_layouts_used_cumulative']==196 and cl['comparison_layouts_remaining']==0 and al['comparison_layouts_cumulative_ceiling']==156
assert ret['new_payload_bytes_since_audit']==1412887300
attp=R/'ChatGPT/world_model/attestations/20261114_ib14_local.json';att=read(attp)
assert att['passed'] and att['tests_run']==421 and not att['skips'] and att['full_suite_rerun']
for row in att['files']:assert sha(R/row['path'])==row['sha256'],row['path']
assert sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')==ctl['production_manifest_sha256']
owners=[]
for job in ctl['jobs']:
    p=D/(job['id']+'_owner.result.json');v=read(p)
    assert v['exit_code']==0 and v['accounting']['active_processes']==0
    assert not any(x.get('result')==str(p) for x in j['owners']) and sha(R/job['worker'])==job['sha256']
    owners.append(dict(result=str(p),seconds=v['elapsed_seconds'],state=v['state'],exit_code=0,active_processes=0,
        peak_memory_bytes=v['accounting']['reported_peak_job_memory_bytes'],source='codex_initialization_selection_repair'))
    job.update(status=v['state'],elapsed_seconds=v['elapsed_seconds'])
assert len(owners)==7 and ctl['unowned_failed_launch_seconds']==0
owned=sum(v['seconds'] for v in owners);total=owned;remaining=round(ctl['starting_owned_seconds']-total,2)
assert total<ctl['reservation_owned_seconds'] and remaining>=500
stamp=datetime.now(timezone.utc).isoformat();wall=(datetime.fromisoformat(stamp)-datetime.fromisoformat(ctl['written_utc'])).total_seconds()
status='OPT_IN_SELECTION_REPAIRED_TESTED_REAL_MORPHOLOGY_UNVERIFIED'
ctl.update(status=status,closed_utc=stamp,owned_seconds_charged=owned,total_processing_seconds_charged=total,
    owned_seconds_remaining=remaining,retained_failed_owners=0,tests_passed=421,tests_skipped=0,full_suite_rerun=True,
    new_terrain_attempts=0,new_layouts=0,source_admissions=0)
save(D/'CONTROL.json',ctl)
save(D/'DESIGN_REFERENCE_CORRECTION.json',dict(original='SELECTION_DESIGN.md',original_sha256=sha(D/'SELECTION_DESIGN.md'),
    correction='The cited tree-pooling discussion is section4.1, not4.2. The initial design remains unchanged because the attestation binds its bytes.',
    production_documentation_correct=True,numerical_change=False))
next_work='One explicit v145 full-size inland comparison and one review are proposed, using500 existing seconds and1.3GB. New attempt/layout approval is required; no added processing time or storage. Preserve all controls, source targets, seed and bounds. No automatic retry. Full LP stays held.'
record=R/'ChatGPT/world_model/INITIALIZATION_SELECTION_REPAIR_2026-11-14.md';assert not record.exists()
base='''# Initialization selection repair, 14 November 2026

Serves S1: repair the initialization flattening exposed by the saved full inland
frame, on the shortest path to generated50 m Lishan/Palantine terrain. The author
asked to proceed with fixes. This pass uses existing resources and generates no
new real terrain or styled layout. Manifestv6 and full LP holds remain unchanged.

## Diagnosed mechanisms and rejected shortcut

The saved request needs at least46.332611 m error from its raw bounds, while its
recorded feasible bracket is73.048019 m. Thus outlier clipping alone cannot
explain the real result. A separate analytical outlier changes96 remote cells
despite a known feasible clipped request. That coupling is real but is not
changed in this repair: forest search and the original request remain intact.

The fixed-forest branch fixture proves root-first selection can raise an entire
upstream subtree to satisfy a downstream request. Reversing the traversal lowers
mean bias, but the33x33 fixture's median slope deteriorates from0.118593 to
0.018106 degrees. That shortcut is rejected and retained as negative evidence.

On the same forest and closed intervals, the independent Clarabel quadratic
oracle reduces squared request error from811.338197 to550.866585 m2. Its feasible
float32 realization has550.869104 m2 error, mean upward bias0.163749 m instead
of0.436615 m, and median slope0.174099 instead of0.118593 degrees. Demeaned
perturbation variance is lower,0.338842 instead of0.450402 m2; improvement in
error/bias/median slope is not a claim that every measure of detail improves.
The unchanged requested surface has median slope0.618855 degrees, so constraints
still remove substantial detail. All1089 cells drain; fixed controls and bounds
are exact. Float32 feasibility correction is at most0.000022889 m here.

## Opt-in implementation and verification

The existing requested-path projector now offers bounded_tree_l2 selection.
It pools conflicting requests over the retained tree using original target sums,
closed bounds and stable minimum-frontier ordering, then restores exact float32
feasibility. This changes only final height selection. It is not a new drainage
framework, a new forest search, a full-grid sparse solve or an exact float32
optimizer. Continuous fixed-forest least-squares fitting and morphology acceptance
remain distinct. The bounded extension and numerical implementation are checked
independently of the [tree-pooling reference](https://web.eecs.umich.edu/~qstout/pap/StrictIso.pdf),
section4.1. The initial design's section4.2 citation is corrected separately.

Version145 comes from a patcher, changing exactly the two projection selection
arguments in v144. The existing adapter selects it only for the explicit
bounded_l2_witness recipe and binds every called code identity. Old recipe
approval cannot release this method. Existing default/null outputs remain
bit-identical. No frozen producer or manifest identity is rewritten.

All43 small comparisons against independent Clarabel optima pass, including
branching, chains, multiple roots, unequal drops, active bounds and fixed interior
nodes. A262144-node abstract forest passes exact float32 bounds and every edge
drop; its warmed pooling kernel takes0.038883 seconds. This is not real-frame
timing. Named arrays plus returned vector use72 bytes/cell plus256 bytes, or
854221288 bytes at the inland size, excluding existing callers and runtime.
No large sparse quadratic program is proposed.

Six new regressions verify branching/bound optima, pool ordering, representable
positive drops, null/default equality, determinism, infeasible/input refusal,
the complete metric constructor, stored22-field readback/resume and recipe/code
custody. Independent read-only design/code review found no actionable issue.
The full local suite passes421 tests, zero skips. All10948 pre-run identities
and the complete file set match. The prototype's function bodies match production
exactly after excluding comments/docstrings. Hosted Actions were not used.

## Readiness and next decision

Implemented and locally tested: the new opt-in selector and its existing-pipeline
integration. Analytically supported: fixed-forest fitting, exact constraints and
the small-fixture improvement. Not verified: new real-frame performance, visible
morphology, unchanged reference-range success or novelty. No new terrain is
scientifically validated or author-accepted. The eleven banks across nine held
classes, final shoreline and marine construction remain separate LP blockers.

The [prepared comparison](evidence/ib14/NEXT_ROUND_PLAN.json) requests one terrain
attempt and one R117 review layout, using500 seconds and1.3GB from existing
resources. It preserves the11.86-million-cell frame, controls, source targets,
seed, grades and local adjustment/cut bounds. The420-second candidate cap has
96.68 seconds above the prior323.32-second completion. This is a bounded allowance,
not a runtime promise. Verification45 seconds and rendering20 seconds are based
on prior32.78/7.52-second measurements. The same16GiB owner and24GiB available-host
preflight apply; four CPUs and one numerical thread remain. One candidate, no
automatic retry or replacement layout. Full LP remains held. Approval is pending
and no attempt/layout credit has been added.

Evidence: [solver and scale verification](evidence/ib14/pooling_r1/out/VERIFY.json),
[integration proof](evidence/ib14/INTEGRATION_PROOF.json),
[local attestation](attestations/20261114_ib14_local.json).
'''.encode()
pointer=('**14 November - initialization selector repaired and421 local tests pass; real morphology unverified.** '
    'Saved-frame bounds do not alone explain flattening. Reversed traversal worsens the analytical median slope and is rejected. '
    'Opt-in v145/bounded_l2_witness uses bounded tree least-squares selection on unchanged requested paths, controls, grades and caps. '
    'All43 independent small solver comparisons and a262144-node abstract forest pass; six new integration regressions preserve defaults and stored custody. '
    'The33x33 fixture reduces squared error32.10 percent, mean bias62.50 percent and raises median slope46.80 percent; not all variation measures improve. '
    'Fresh full suite421 tests, zero skips; all10948 input identities/file set match. Seven owners close without failure. '
    f'{remaining:.2f} processing seconds remain. Attempts19/19; layouts196/allowance156 preserve historical40 overrun, none available. '
    'A500-second/1.3GB existing-resource full inland comparison requests one attempt and one review only, pending/uncredited. '
    'No new terrain/layout/source or scientific acceptance; full LP and marine/bank holds remain. '
    'Record: ChatGPT/world_model/INITIALIZATION_SELECTION_REPAIR_2026-11-14.md.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    write(p,bom+pointer.encode()+nl*2+raw[len(bom):])
def replace(rel,old,new):
    p=R/rel;raw=p.read_bytes();assert raw.count(old.encode())==1,rel;write(p,raw.replace(old.encode(),new.encode()))
replace('README.md','Saved-stage analysis localizes flattening to initialization; a small analytical diagnosis is next, with no new real attempt or layout. Scientific and full-plate readiness remain unproved.',
    'Saved-stage analysis localizes flattening to initialization. The [opt-in selector repair](ChatGPT/world_model/INITIALIZATION_SELECTION_REPAIR_2026-11-14.md) now passes43 independent solver comparisons and421 local tests, preserving default behavior and physical bounds. Its analytical fixture improves height error, bias and median slope; real-frame morphology remains unverified. One new inland comparison and review are proposed using existing time/storage. Scientific and full-plate readiness remain unproved.')
replace('ChatGPT/world_model/attestations/README.md',
    'Current evidence: [14 November ft14 carried local pass](20261114_ft14_local.json),415 tests with zero skips under all10,945 unchanged identities and the complete input set. No fresh suite or production edit. The approved retry saves independently verified drainage and fixed controls, while morphology remains held. The prior fu14 failure/repair and fm14 partial evidence remain unchanged.',
    'Current evidence: [14 November ib14 fresh local pass](20261114_ib14_local.json),421 tests with zero skips under all10948 pre-run identities and the complete input set. Six new regressions cover explicit bounded L2 selection, default preservation and stored authority/custody. Independent analytical oracles pass; new real morphology is unverified. The prior ft14 held terrain and fu14/fm14 records remain unchanged.')
replace('ChatGPT/world_model/attestations/README.md',
    '1. Finish the implementation and tests, then commit the source locally before running it. Record that tested revision and capture SHA-256 hashes of any relevant retained inputs outside Git before the run. Keep relevant production, test, profile and dependency inputs unchanged during the run.',
    '1. Finish implementation and capture the complete relevant source/input file set and SHA-256 hashes before the run. Follow the live author testing order: when tests precede the source commit, record a null tested revision, the base revision and exact pre-run identities, then recheck them after commit. If source is already committed, record that tested revision. Keep all relevant inputs unchanged during the run.')
replace('ChatGPT/world_model/attestations/README.md',
    'The JSON attestation binds the tested source revision rather than its own future commit ID, avoiding a self-reference.',
    'The JSON attestation binds the tested source revision or exact pre-run file identities rather than its own future commit ID, avoiding a self-reference.')
testing=R/'ChatGPT/world_model/TESTING.md'
write(testing,testing.read_bytes()+b'\n\n`test_bounded_l2_selection.py` adds six regressions for explicit v145 bounded tree selection: branching optima, active bounds retaining original targets, pool order, positive representable drops, exact default/null behavior, determinism/refusal, metric constructor, stored readback/resume and changed-recipe/code rejection. The ib14 full local pass is421 tests with zero skips, bound to10948 pre-run inputs. Forty-three independent small solver comparisons and one abstract262144-node scale check are separately retained; they do not certify real morphology. Historical415-test evidence remains unchanged.\n')
O.mkdir()
for i,p in enumerate((lp,rp)):shutil.copy2(p,O/f'before_{i}_{p.name}')
summary=dict(written_utc=stamp,owners_reconciled=7,retained_failed_owners=0,wall_seconds_since_reservation=wall,
    owned_seconds_charged=owned,total_processing_seconds_charged=total,remaining_seconds=remaining,
    tests_passed=421,skips=0,full_suite_rerun=True,local_attestation=attp.relative_to(R).as_posix(),local_attestation_sha256=sha(attp),
    new_terrain_attempts=0,new_layouts=0,source_admissions=0,newly_qualified_banks=0,full_lp_plate_held=True,
    production_manifest_unchanged=True,reclaimed_bytes=0,next=next_work)
write(record,base)
paths={p for p in D.rglob('*') if p.is_file()}|{record,attp,R/'README.md',testing,R/'ChatGPT/world_model/attestations/README.md'}|{R/x for x in docs}
paths|={R/x for x in ('ChatGPT/world_model/drainage_contracts.py','ChatGPT/world_model/district_carver.py',
    'ChatGPT/world_model/tests/test_bounded_l2_selection.py','v3_new_world/modeling/scripts/l3_plains_stage_v145.py',
    'v3_new_world/modeling/scripts/_s12_patchers/make_plains_stage_v145.py')}
entries=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(paths)]
ip,sp=O/'RETENTION.json',O/'CHECKPOINT.json';charge=size=0;capacity=cl['new_output_bytes_remaining']
for _ in range(16):
    tail=(f'\n## Closed resources\n\nSeven owners closed without failure. Charged **{total:.9f} processing seconds** and **{charge:,} bytes**. '
        f'Remaining **{remaining:.2f} seconds and {capacity-charge:,} bytes**. No new credits, terrain attempts, layouts, source admissions, deletion or move. '
        'Attempts19/19; layouts196/allowance156 retain the historical40 overrun. The proposed500 seconds and1.3GB fit the current balance; only one attempt and one layout need approval. '
        f'Wall-clock since reservation: {wall:.3f} seconds. Files inventoried: {len(entries)+2}.\n')
    write(record,base+tail.encode());row=next(v for v in entries if v['path']==record.relative_to(R).as_posix());row.update(bytes=record.stat().st_size,sha256=sha(record))
    summary.update(new_payload_bytes=charge,remaining_output_bytes=capacity-charge)
    raw=(json.dumps(summary,indent=2)+'\n').encode();payload=sum(v['bytes'] for v in entries)+len(raw)+size
    save(ip,dict(written_utc=stamp,files=entries+[dict(path=sp.relative_to(R).as_posix(),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())],inventory_bytes=size,new_payload_bytes=payload,active_owners_uncharged=[]))
    actual=ip.stat().st_size
    if actual==size and payload==charge:break
    size=actual;charge=sum(v['bytes'] for v in entries)+len(raw)+actual
else:raise AssertionError('Inventory did not stabilize')
write(sp,raw);assert 0<charge<ctl['reservation_output_bytes'] and capacity-charge>=1300000000
j['owners'].extend(owners);j['new_owned_seconds']+=owned
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds']+j.get('non_owner_advisory_seconds_charged',0)
j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp['charged_seconds_this_cycle']+=total;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+total,2);cl['owned_seconds_remaining']=remaining
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+total,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-total,2)
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge
cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['initialization_selection_repair_20261114']=dict(record=str(record),checkpoint=str(sp),inventory=str(ip),attestation=str(attp),next=next_work)
j['qualification_round_20261110']['next']=next_work;j['status']=fp['status']=status;j['written_utc']=stamp
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes'] and [sha(lp),sha(rp)]==before
save(lp,j);ret['new_payload_bytes_since_audit']+=charge;ret.update(current_free_disk_bytes=free,written_utc=stamp)
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp,included_in_audit_closing_baseline=False));save(rp,ret)
print(json.dumps(summary,indent=2))
