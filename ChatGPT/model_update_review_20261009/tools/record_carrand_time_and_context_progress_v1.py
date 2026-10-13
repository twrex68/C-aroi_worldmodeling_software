"""Record the new time policy, exact continuation and unrepaired context gap."""
import copy
from datetime import datetime, timezone
import json
import re
from prepare_carrand_region143_context_v3 import ROOT, P, E, T, read, ref, save
from launch_carrand_scoped_worker_v5 import bound, validate_policy


def job(stem):
    path = E+stem+'.json'; r = read(path)
    assert r['accounting']['active_processes'] == 0 and not r['changed']
    row = dict(receipt=ref(path), passed=r['passed'], seconds=r['seconds'],
        peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes'], output_bytes=r['final_output_bytes'])
    if r.get('result', {}).get('control'):
        bound(r['result']['control']); row['control'] = r['result']['control']
    return row


def main():
    stems = ['carrand_fit_region_143_preparation_support_v1', 'carrand_fit_region_143_preparation_support_v2',
        'carrand_region143_setup_diagnostic_v1', 'carrand_fit_region_143_context_part_01_v2',
        'carrand_fit_region_143_context_part_02_v2', 'carrand_fit_region_143_context_part_03_v2',
        'carrand_region143_context_lake_gaps_v1', 'carrand_region143_context_lake_gaps_v2',
        'carrand_northern_segment_022_v1', 'carrand_northern_segment_023_v1', 'carrand_northern_segment_024_v2']
    jobs = [job(s) for s in stems]
    assert [s for s, j in zip(stems, jobs) if not j['passed']] == [stems[0], stems[5], stems[6]]
    step = read(E+stems[-1]+'.json'); control = read(step['result']['control']['path'])
    old_cfg = read(P+'carrand_northern_segment_023_v1.json'); new_cfg = read(P+stems[-1]+'.json')
    validate_policy(new_cfg)
    assert old_cfg['worker_source'] == new_cfg['worker_source']
    assert old_cfg['algorithm_signature'] == new_cfg['algorithm_signature']
    for k, v in old_cfg['inputs'].items():
        if k not in ('previous_growth', 'provenance_dependencies'): assert v == new_cfg['inputs'][k], k
    assert control['completed_steps'] == 24 and all(control['checks'].values()) and step['limits']['wall_seconds'] == 1800
    plan = read(jobs[1]['control']['path']); gap = read(jobs[7]['control']['path'])
    assert plan['owned_cells'] == 1399172 and gap['unsupported_cells'] == 1 and not gap['repaired']
    pres = read(E+'carrand_data_preservation_v37.json'); assert pres['passed']
    assert pres['summary']['asset_count'] == pres['summary']['matching_existing_binding'] == 1306
    launch = read(E+'carrand_northern_growth_chain_v2_launch.json')
    chain = read(E+'carrand_northern_growth_chain_v2/START.json')
    assert chain['controller_pid'] == launch['controller_pid'] and chain['first_step'] == 25
    assert not (ROOT/E/'carrand_northern_growth_chain_v2/STOPPED.json').exists()
    for r in chain['sources']: bound(r)
    finding = dict(schema='carrand-time-and-context-progress-v1', written_utc=datetime.now(timezone.utc).isoformat(),
        policy=ref(P+'carrand_northern_execution_policy_v4.json'), approval=ref(P+'carrand_northern_execution_approval_v4.json'),
        jobs=jobs, policy_change=dict(previous_wall_seconds=600, current_wall_seconds=1800,
            other_limits_unchanged=True, original_worker_unchanged=True, numerical_signature_unchanged=True,
            nonparent_numerical_inputs_unchanged=True, exact_checkpoint_continuation=True,
            enforced_receipt=ref(E+stems[-1]+'.json'), checks=control['checks']),
        support=dict(control=jobs[1]['control'], source_bbox=plan['source_bbox'],
            context_bbox=plan['proposed_context_bbox'], source_cells=plan['source_cells'],
            missing_context_cells=plan['missing_context_cells'], parts=len(plan['parts']),
            owned_cells=plan['owned_cells'], family_rough_cells=plan['family_rough_cells'],
            upland_type_cells=plan['upland_type_cells'], complete_nonlocal_operands_verified=False),
        setup_incident=ref(E+'carrand_region143_profile_setup_native_fault_v1.json'),
        profile_setup_diagnostic=jobs[2],
        context_exports=dict(completed_parts=[1,2], refused_part=3, unexecuted_parts=[4,5],
            stopped=ref(E+'carrand_fit_region_143_context_exports_v2/STOPPED.json'), automatic_retry=False),
        physical_gap=dict(diagnostic=jobs[7]['control'], witness=gap['payload'], native_yx=[2090,4333],
            current_kind=0, original_water_code=5, finite_surface=False, finite_depth=False,
            roundtrip_error_cells=gap['max_roundtrip_error_cells'],
            earlier_assignment=ref(E+'carrand_reaches_v3.work/CARRAND_NORTHERN_REACHES_v1.json'),
            earlier_pocket_cells_yx=[[2090,x] for x in range(4328,4334)],
            earlier_meaning='Six bookkeeping cut pixels in a dead-end bay belong to Carrand at its individual level.',
            repair_implemented=False, migration_guard_relaxed=False, new_geography_selected=False),
        preservation=dict(catalogue=ref(E+'carrand_data_preservation_v37.json'), **pres['summary'],
            stable_through_northern_step=24, stable_region12_steps=2, independent_backup_verified=False),
        controller=dict(handoff=ref(E+'carrand_time_policy_controller_handoff_v1.json'),
            launch=ref(E+'carrand_northern_growth_chain_v2_launch.json'), start=ref(E+'carrand_northern_growth_chain_v2/START.json'),
            pid=launch['controller_pid'], start_utc=launch['controller_start_utc'], first_step=25,
            cooperative_boundary_holds=True, automatic_retry=False, active_sources_unchanged=True),
        minor_refusals=[
            'First support profile lacked held_passes. Fresh v2 binds it and retains the failed v1 partial NPZ.',
            'First lake-gap diagnostic required bytes on a historical SHA-only binding; v2 checks SHA and bytes when present.',
            'Sandbox denied starting installed Python for time-policy setup. No script ran; approved host execution succeeded.',
            'First controller retirement refused the original conhost child before mutations. Read-only inspection identified it; v2 allows only that exact console and no descendants.',
            'Initial time-limit clarification was redundant with prior 600-second approval; author then explicitly selected 1800 seconds.',
            'Read-only navigation attempted a nonexistent repository README and literal rg globs; corrected reads used the repository guide and rg filename filters.'
        ], terrain_complete=False, whole_fits_complete=False, hydrology_complete=False)
    finding_path = E+'carrand_time_and_context_progress_v1.json'; save(finding_path, finding)
    old_path = P+'carrand_system_contract_v88.json'; old = read(old_path); c = copy.deepcopy(old)
    c['supersedes'] = ref(old_path)
    c['status'] = ('Author-approved per-job wall limit is now 1800 seconds; all other limits unchanged. '
        'Northern step 24 passed from the exact preserved state and a new serial controller continues steps 25-300. '
        'Region 143 post-saddle context is planned; parts 1 and 2 exported. Part 3 correctly refuses one missing '
        'Carrand pocket cell. The old six-cell Carrand assignment is located; physical depth/level carry repair remains. '
        'All attempts are preserved in catalogue v37. Full preparation, remaining growth, whole fits, final terrain and hydrology remain.')
    c['time_and_context_progress_v89'] = ref(finding_path)
    c['prior_authorized_northern_resources_v88'] = copy.deepcopy(old['authorized_northern_resources'])
    c['authorized_northern_resources'].update(approval=finding['approval'], policy=finding['policy'],
        enforcement=ref(E+stems[-1]+'.json'), wall_seconds=1800)
    c['prior_pending_northern_step_time_decision_v88'] = copy.deepcopy(old['pending_northern_step_time_decision'])
    c['pending_northern_step_time_decision'] = dict(approved=True, approval=finding['approval'], resolved=True,
        question=None, current_wall_seconds=1800, prior_decision=ref(old_path))
    c['data_retention']['previous_audit'] = old['data_retention']['audit']
    c['data_retention']['audit'] = finding['preservation']['catalogue']
    c['next_work'][0] = ('Use policy v4 and scoped launcher v5 for future scoped jobs (1800 seconds, four cores, '
        '12 decimal GB, 256 MiB, serial, one attempt, no retry). Northern controller v2 starts after verified step 24; '
        'use its cooperative HOLD/ACK/RELEASE boundary records for regional serial slots. Old controller 51192 '
        'was deliberately retired, never resume it. Repair physical carry of six previously assigned Carrand pocket '
        'pixels (2090,4328..4333) at source; preserve existing approved bed arrays and keep lake-identity guard strict. '
        'Prove exact unchanged existing cells, then export fresh context part 3 and remaining 4/5, using the two '
        'preserved successful parts if byte-compatible. Verify complete post-saddle context, then original transient '
        'preparation including family-3 K-noise at 16/8/4 km with original normalization/casting order, final native '
        'ownership and fine-grid proof. Region 12 remains at two raw steps; Region 121 and other complete fit '
        'dependencies remain. Complete growth before whole fits, final joins, review and hydrology.')
    save(P+'carrand_system_contract_v89.json', c)
    status = ('**Current Saral integration:** [Contract v89](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v89.json>) '
        'records the author-approved 1,800-second job limit, verified exact continuation through northern step 24 and the replacement serial controller. '
        'Region 143 retains its 1,399,172 post-saddle movable cells; two context parts passed, while a strict water-identity check located one missing Carrand pocket cell. '
        'The earlier six-cell lake assignment is documented; its physical carry repair remains. Catalogue v37 preserves all completed and failed data. '
        'Complete preparation, growth, fits, final terrain, review and hydrology remain.')
    for name in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md'):
        path = ROOT/'ChatGPT/world_model'/name
        with path.open('r',encoding='utf-8',newline='') as f: text=f.read()
        text, n = re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*', status, text); assert n == 1
        text = re.sub(r'\[integrity catalogue v\d+\]\(<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_data_preservation_v\d+\.json>\)',
            '[integrity catalogue v37](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_data_preservation_v37.json>)',text)
        if name == 'HANDOFF_CARRAND_PILOT.md':
            runtime = ('**Runtime follow-up:** Contract v89 / SI-218-222: northern controller v2 PID %d (start %s) '
                'continues after verified step 24. Old held controller 51192 was deliberately retired after exact checkpoint and serial-slot checks; do not resume it. '
                'Use cooperative HOLD_<token>.json / ACK_<token>.json / RELEASE_<token>.json records in carrand_northern_growth_chain_v2 for between-step slots. '
                'Holds must name the controller PID and reason; release binds the hold path/hash/bytes. Wait for acknowledgement and terminal numerical accounting before another job. '
                'Policy v4 / launcher v5 enforce 1,800 seconds, four cores, 12 decimal GB and 256 MiB, serial, one attempt and no automatic retry. '
                'Region 143 part 3 remains refused for missing physical Carrand pocket support; parts 4/5 are prepared but unexecuted. '
                'Catalogue v37 covers through northern step 24 and Region 12 step 2; later active outputs need the next catalogue.') % (launch['controller_pid'],launch['controller_start_utc'])
            text, n = re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*', runtime, text); assert n == 1
        with path.open('w',encoding='utf-8',newline='') as f:f.write(text)
    audit = f'''

## SI-218: Region 143 post-saddle preparation support

The new plan carries the applied saddle fields before selection and context measurement. It retains {plan['owned_cells']:,} selected movable cells, a {plan['source_cells']:,}-cell source buffer and {plan['missing_context_cells']:,} outer-context cells in 38 tiles / five parts. Owned uplands comprise 679,973 type-0 and 719,199 type-2 cells; 7,319 non-upland family-3 cells require the original additional K-noise operands. No full transient preparation or final growth ownership is claimed. The initial profile omitted the held-pass inventory and failed after saving a 33,218-byte partial NPZ. A fresh explicit profile adds that input; all nine support checks pass. Both attempts and the partial payload remain.

## SI-219: profile-setup native fault and explicit recovery

PowerShell profile construction aborted with 0xC0000005 in DynamicMethod.CreateDelegate / expression compilation. The retained incident records the trace excerpt, empty dependency manifest and copied unexecuted runner. No runnable context profile or worker had been created. An initial mixed-format listing obscured the empty file; the recovery guard refused that assumption before writing anything. Fresh inspection found it and the corrected incident binds its exact zero bytes. No root cause is established. One explicit owned diagnostic exercised the installed PowerShell runtime and JSON/expression fixture: six checks pass, zero active children. This does not prove host stability. No runtime or host configuration changed. A versioned standard-library Python builder now prepares profiles; the numerical sources remain unchanged. The native-fault record and both recovery helpers are retained.

## SI-220: strict water migration found a missing Carrand pocket

Context exports 1 and 2 passed; part 3 failed the existing lake-identity guard before publishing an array. Parts 4 and 5 remain unexecuted, with no automatic retry. The first diagnostic hit a historical SHA-only binding lacking the newer bytes field; its successor verifies SHA and verifies bytes where supplied. The successful scan checks every outer tile and locates exactly one unsupported original-water cell at native (2090,4333). Current kind/feature are zero and the northern level and depth are non-finite. Projection round-trip error is only {gap['max_roundtrip_error_cells']:.16g} cells, ruling out the proposed integer-rounding explanation.

The earlier reaches-v3 record explicitly assigns six bookkeeping-cut bay cells (2090,4328..4333), still original mask code 5, to Carrand and its individual surface. The named-lake bed builder uses mask==1, while northern physical fields omit this side pocket. The located assignment explains the missing carry. A source repair and exact-preservation proof remain; neither an arbitrary depth nor a land replacement is approved or implemented. The identity guard stays strict and all diagnostic coordinates/fields are saved. This is an integration omission, not an author request to redraw the lake.

## SI-221: explicit 30-minute limit and exact checkpoint continuation

The prior instruction had already approved 600 seconds; an unnecessary clarification was corrected in conversation. The author then explicitly answered “30 minutes (1,800 seconds)” to question call_2fa5ab099bbd405dbc56912f800e5ff8. Approval v4 and policy v4 bind that answer. Only wall_seconds changes: four cores, 12,000,000,000 bytes RAM, 268,435,456 output bytes, serial execution, one attempt, two job processes and no automatic retry remain. Launcher v5 validates the previous policy chain and requires exact equality of every other policy field. Historical policy/approval/receipts remain unchanged.

Northern step 24 passed in {step['seconds']:.3f} seconds under the new cap with {len(control['checks'])} passing checks. The worker, algorithm signature and non-parent numerical inputs are identical. Actual erosion received the exact float64 parent state; previous history, ledgers and pit baseline remain exact, with fixed cells, native shore floors and conservation checks passing. No timeout is induced to demonstrate a longer budget.

The held orchestration shell's first retirement guard refused its console host before any mutation. Read-only inspection identified only conhost.exe PID 41328, created with the original controller, with no descendants. A fresh helper accepts only that exact console identity. It verifies steps 23/24 and acquires the exclusive serial lock before retiring controller PID 51192; no worker/launcher was interrupted. The old chain lacked its step-23 RESULT because its shell was held, but the independently completed step-23 receipt/control/checkpoint are bound in the handoff. New controller v2 PID {launch['controller_pid']} continues steps 25-300 from step 24 with cooperative boundary holds, pinned sources, disk reservation and stop-on-first-failure. It does not rerun completed steps.

## SI-222: retained data and continuation

Catalogue v37 passes all 1,306 asset bindings / 5,594,996,516 bytes, including all 1,281 previously catalogued assets, 1,075 array containers, 165 checkpoint blobs and 66 review images. Both original inputs remain unchanged. This snapshot includes northern step 24, Region 12 step 2, partial/failed preparation output, the two context exports and the gap witness. Later controller outputs are outside this stable snapshot until separately verified. This is integrity preservation, not an independent backup.

Sandbox process-start denial required approved host execution of the existing interpreter; neither denied invocation ran. Read-only navigation also encountered a nonexistent repository README and literal rg glob paths, corrected without mutations. All failed helpers and attempts are retained. Contract v89 preserves earlier scientific decisions, updates current resource/retention pointers and records the unresolved six-cell carry repair. Repair and prove that omission, then complete post-saddle context and preparation before further regional growth, whole fits, final joins, review and hydrology. No new geography, depth choice or terrain adoption is claimed.
'''
    with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('a',encoding='utf-8',newline='') as f:f.write(audit)
    run = ('\n\n## 12 October: author extends scoped jobs to 30 minutes\n\n'
        'Contract v89 / SI-218-222: approval v4 and policy v4 change only wall_seconds from 600 to 1800. Use '
        'launch_carrand_scoped_worker_v5.py with newly bound profiles; old immutable profiles retain their historical limits. '
        'Four cores / 12 decimal GB / 256 MiB output, serial jobs, one attempt and no automatic retry remain. '
        'Exact northern step 24 passed. Controller v2 continues from it, with cooperative between-step holds. '
        'Old held controller 51192 was safely retired, not resumed. Catalogue v37 verifies 1,306 assets / 5,594,996,516 bytes. '
        'Region 143 source-context part 3 correctly refuses one omitted Carrand pocket cell; the six-cell prior Carrand assignment '
        'is located, but physical repair remains. The PowerShell setup native fault, diagnostic pass, partial outputs and ordinary guard '
        'refusals are retained. No native-fault cause or overall host stability is claimed. Continue via the current handoff.\n')
    with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('a',encoding='utf-8',newline='') as f:f.write(run)
    print(json.dumps(dict(passed=True, contract='v89', wall_seconds=1800, stable_northern_step=24,
        open_gap_cells_in_context=1, assets=1306, controller_pid=launch['controller_pid'])))


if __name__ == '__main__': main()
