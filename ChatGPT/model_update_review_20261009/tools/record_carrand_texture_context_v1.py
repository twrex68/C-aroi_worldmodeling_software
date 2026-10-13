"""Record verified context arrays, remaining dependencies and a scoped estimate."""
import copy
import datetime
import os
import re
from prepare_carrand_region143_context_v3 import ROOT, P, E, read, ref, passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v1 import held

identity = held('texture_context_v1')
ack_path = E+'carrand_continuation_chain_v2/ACK_texture_context_v1.json'
ack = read(ack_path)
assert ack['next_task']['region'] == 121 and ack['next_task']['step'] == 131
stems = ('carrand_texture_raw_context_plan_v1', 'carrand_texture_raw_contexts_v1',
         'carrand_texture_raw_contexts_verified_v1', 'carrand_texture_saddle_contexts_v1',
         'carrand_texture_saddle_contexts_verified_v1', 'carrand_texture_context_recovery_v1',
         'carrand_texture_context_metadata_v1', 'carrand_bounded_preservation_v5')
receipts = {s: passed(s)[0] for s in stems}
controls = {s: r['result']['control'] for s, r in receipts.items()}
docs = {s: read(r['path']) for s, r in controls.items()}
plan = docs['carrand_texture_raw_context_plan_v1']
raw = docs['carrand_texture_raw_contexts_verified_v1']
carry = docs['carrand_texture_saddle_contexts_v1']
proof = docs['carrand_texture_saddle_contexts_verified_v1']
assert len(proof['regions']) == 59 and proof['owned_cells'] == 28670
assert proof['context_cells'] == 4297576 and proof['regional_checks'] == 2714
assert raw['regional_checks'] == 6725
assert carry['saved_saddle_regions'] == [180, 181, 182, 184, 185]
assert not proof['all_preparation_context_gates_passed']
unresolved = proof['unresolved_preparation_contexts']
assert len(unresolved) == 24
by_gate = {}
for row in unresolved:
    for gate in row['failed_checks']:
        by_gate.setdefault(gate, []).append(row['initial_region'])
assert by_gate['hills_whole_components_present'] == [67, 89]
assert by_gate['hills_upland_contact_halo_complete'] == [67, 89]
assert len(by_gate['all_needed_fjord_water_donors_proven']) == 24
catalogue_path = E+'carrand_data_preservation_v61.json'
catalogue = docs['carrand_bounded_preservation_v5']
assert catalogue['passed'] and catalogue['summary']['asset_count'] == 4943
catalogue_bytes = (ROOT/controls['carrand_bounded_preservation_v5']['path']).read_bytes()
with (ROOT/catalogue_path).open('xb') as f:
    f.write(catalogue_bytes)
    f.flush()
    os.fsync(f.fileno())
assert (ROOT/catalogue_path).read_bytes() == catalogue_bytes

old_path = P+'carrand_system_contract_v112.json'
old = read(old_path)
new = copy.deepcopy(old)
new['supersedes'] = ref(old_path)
new['status'] = (
    'All 63 original smaller regions retain complete erosion and independently verified native returns (687724 owned cells). '
    'All 59 additional texture contexts are now assembled and independently verified before and after existing saddle effects: '
    '4297576 context cells and unchanged 28670 owned cells. Five use the exact saved Region121 saddle application. '
    '35 contexts pass the measured spatial gates; 24 need broader nearest-water donors, including two needing whole hill components/contact halos. '
    'Original noise and global group operands, driver preparation and erosion remain for the 59. '
    'Large-region queue is held before Region121 step131 for delivery, then continues unchanged. '
    'Whole fitting, terrain integration, hydrology, representative reuse proof and final author review remain.')
new['texture_context_v113'] = dict(
    raw_plan=controls['carrand_texture_raw_context_plan_v1'],
    raw_contexts=controls['carrand_texture_raw_contexts_v1'],
    raw_verification=controls['carrand_texture_raw_contexts_verified_v1'],
    post_saddle_contexts=controls['carrand_texture_saddle_contexts_v1'],
    post_saddle_verification=controls['carrand_texture_saddle_contexts_verified_v1'],
    additional_regions=59, context_cells=4297576, unchanged_owned_cells=28670,
    raw_checks=6725, post_saddle_checks=2714, reused_contexts=22,
    exported_tiles=152, export_jobs=5, exported_cells=2451432,
    saved_saddle_regions=[180,181,182,184,185],
    measured_spatial_gates_passed_regions=35, unresolved_by_gate=by_gate,
    all_measured_preparation_context_gates_passed=False,
    original_noise_and_global_group_operands_complete=False,
    additional_regions_driver_prepared=False, additional_regions_eroded=False,
    large_growth_snapshot=dict(region121=130, region143=57, northern=31, region12=2),
    shell_fault=ref(E+'carrand_texture_context_shell_fault_v1.json'),
    recovery=controls['carrand_texture_context_recovery_v1'],
    metadata=controls['carrand_texture_context_metadata_v1'],
    preservation=ref(catalogue_path), boundary_ack=ref(ack_path))
new['next_work'][0] = (
    'After final metadata delivery and local commit release only HOLD_texture_context_v1 on controller21780. '
    'Continue its unchanged large-region queue at Region121 step131. All original63 smaller native returns remain complete. '
    'For the59 additional texture regions, preserve verified raw/post-saddle contexts, repair24 incomplete nearest-water donor searches '
    'and whole hill components/contact halos for67/89, then prove original noise and global group operands. '
    'The35 currently passing measured spatial gates are not yet declared ready for native preparation. '
    'Run original preparation, working-grid verification, inherited erosion schedules, native returns and post-fit context before whole fits. '
    'Do not modify the pinned live controller plan or substitute un-eroded source heights for raw growth.')
new['next_work'][-1] = (
    'Cataloguev61 preserves4943 assets including all prior arrays and input identities, new context exports/raw/post-saddle/geometry arrays '
    'and Region121 checkpoints through130. Both shell faults and bounded recoveries remain explicit; the native CLR fault cause is unknown. '
    'Use saved Python orchestration through cmd.exe after the PowerShell fault. Later live outputs need the next catalogue. '
    'This is local integrity verification, not an independent backup.')
for key in old:
    if key not in ('supersedes', 'status', 'next_work'):
        assert old[key] == new[key], key
save(P+'carrand_system_contract_v113.json', new)

status = (
    '**Current Saral integration:** [Contract v113](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v113.json>) '
    'retains all 63 original smaller regions with complete erosion and verified native returns (687,724 owned cells). '
    'All 59 additional texture contexts are saved and independently verified before and after existing saddle effects: '
    '4,297,576 context cells with 28,670 owned cells unchanged. Thirty-five pass the measured spatial gates; '
    '24 need broader water-donor searches, including two needing complete hill components/contact halos. '
    'Noise/global group dependencies, preparation and erosion remain for the 59. Whole fitting, terrain integration and hydrology remain. '
    'The delivery snapshot holds controller 21780 before Region 121 step 131; its matching release record governs continuation.')
for name in ('README.md', 'HANDOFF_CARRAND_PILOT.md', 'CARRAND_INPUT_CONTRACT.md', 'CARRAND_RELIEF_METHOD.md'):
    path = ROOT/'ChatGPT/world_model'/name
    text = path.read_bytes().decode('utf-8')
    text, count = re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*', lambda _: status, text)
    assert count == 1
    if name == 'HANDOFF_CARRAND_PILOT.md':
        runtime = (
            '**Runtime follow-up:** Contract v113 / SI-293. Controller 21780, FILETIME 134363945879720415. '
            'ACK_texture_context_v1 binds Region 121 step 131 with no active worker; release after final delivery/commit. '
            'The PowerShell CLR setup fault occurred before any export attempt. File-based Python through cmd.exe and bounded recovery passed; '
            'the native fault cause remains unknown. All five exports and subsequent numeric context checks passed on their first numerical attempts.')
        text, count = re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*', lambda _: runtime, text)
        assert count == 1
    text = text.replace('[integrity catalogue v60]', '[integrity catalogue v61]')
    text = text.replace('/carrand_data_preservation_v60.json>) govern continuation', '/carrand_data_preservation_v61.json>) govern continuation')
    path.write_bytes(text.encode('utf-8'))

note = f'''

## SI-293: complete texture contexts and verified saddle carry; measured remaining preparation dependencies

This milestone advances all59 additional texture regions from admitted sources to complete raw and post-saddle context arrays. The original63 smaller regions remain fully eroded with independently verified native returns (687,724 owned cells). The large queue reached Region121 step130 before acknowledging HOLD_texture_context_v1, with no active numerical worker or interrupted step. Region143 remains57/600, northern31/300 and Region12 2/300. No geography or author ruling changed.

The context plan reused22 identical-current-terrain source providers and exported missing rings for37 contexts in152 tiles across five serial bounded jobs. New exports cover2,451,432 cells; all59 full contexts cover4,297,576 cells with28,670 owned cells unchanged. Assembly retains77,076,025 compressed bytes. Independent global-index reconstruction checks every raw field and passes6,725 regional checks. Existing providers' full source-buffer overlaps are checked numerically; only their source fields are reused, never their ownership masks.

Contexts180,181,182,184,185 receive the exact saved and independently verified Region121 saddle fields, with equality to their entire prepass source crop proven first. The other54 contexts receive the original global casts and neutral saddle fields. Post-saddle arrays retain75,631,332 compressed bytes. Independent native-index comparisons and integer-disk/component reconstruction pass2,714 checks; fixed original heights, floors and all59 ownership masks remain intact. This resolves the five wider-context saddle dependencies from SI-292. The earlier no-saddle support attempt remains failed evidence; it was not relabelled or overwritten.

Measured preparation geometry passes for35 regions. Twenty-four still lack a proven nearest-water donor within current context:67,68,69,70,71,72,73,74,75,77,79,89,93,101,105,108,116,130,132,134,138,139,147,149. Regions67 and89 additionally need complete hill components and their three-cell upland contact halos. These failures remain explicit in the saved control and per-region geometry arrays. Every context contains actual local transient upland cells, although its new owned cells have upland type0, resolving the earlier local-empty-upland concern without forcing any guard. All plateau-clock donor tests pass when evaluated on the driver's actual class5/6 plateau-contact stamp support. The original driver only requests nearest-upland clock values on those stamps; requiring clocks on every isolated ordinary stamp was unnecessarily broad. The verifier independently reconstructs the stamp support and still requires whole-component/contact closure. No driver recipe changed.

Passing these measured spatial gates does not complete preparation. The original noise recipes and global group operands remain to be closed for all59. None of these59 is yet declared driver-prepared or eroded. Whole fitting, lake carry, receiving-channel carving, downstream joins, hydrology and reusable-method proof remain.

Execution finding: PowerShell crashed in module/type resolution before creating any export profile or numerical attempt (chunk7ea6b5, exit-1073741819, internal CLR error0x80131506). Two subsequent inline quoting probes also failed before useful execution. File-based Python through the existing cmd.exe succeeded, confirmed the exact live held controller and zero export attempts, and the bounded recovery diagnostic passed. Each export and context numeric job then passed on its first attempt. The saved fault is carrand_texture_context_shell_fault_v1; its cause remains unknown. This is an orchestration workaround, not a claim to have repaired Windows or PowerShell. A later read-only Python summary launch was denied before process startup in the sandbox; the already authorized escalated runtime succeeded. A cmd rg query with a spaced quoted pattern also failed before useful reading and was corrected with separate unquoted patterns. No numerical job was retried, no install or host change was made, and no data was removed.

Cataloguev61 preserves{catalogue['summary']['asset_count']} assets/{catalogue['summary']['bytes']} bytes and verifies all prior retained assets and original input identities unchanged. New arrays include the exports, raw and post-saddle contexts, preparation geometry and Region121 checkpoints115–130. Catalogue preservation and bounded metadata diagnostics passed. Local integrity verification is not an independent backup. Maintained documentation edits preserve historical line endings by reading and writing bytes.

The author's completion question is answered by estimatev6:40–50% complete/50–60% remaining for Carrand connected terrain, hydrology and representative reuse proof, excluding world rollout. Allow25–35 hours of currently estimable serial compute and roughly4–10 days of continued engineering/validation, excluding author review waits. These are low-confidence planning ranges, not completed-cell percentages or a guaranteed finish date; un-timed later fitting/hydrology and further failures can extend them. Updated context proofs do not justify artificially moving the overall range.

Next: final metadata delivery and local commit, release only HOLD_texture_context_v1 and verify a real step131 worker. Continue the existing large schedules; resolve the24 water-donor and two hill/halo dependencies, then original noise/group operands and all59 preparation/erosion/native returns. The live pinned controller plan remains immutable. Author plates and substantive questions still require a pause when they arise.
'''
with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('ab') as f:
    f.write(note.encode('utf-8'))
with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('ab') as f:
    f.write(('\n\n## 13 October: complete texture contexts and command-runtime workaround\n\n'
        'Contract v113 / SI-293. All59 raw and post-saddle context arrays are preserved and independently verified. '
        '35 pass measured spatial gates;24 water-donor and two whole-hill/contact-halo closures remain, as do original noise/global group operands. '
        'Controller21780 is held before Region121 step131 until final delivery/commit, then RELEASE_texture_context_v1 resumes the unchanged queue. '
        'After the PowerShell CLR setup fault, use file-based Python commands via the existing cmd.exe; do not infer the underlying fault is fixed. '
        'Await setup completion before dependent launches. Policyv4 remains1800seconds,4 affinity slots,12,000,000,000-byte memory, '
        '268,435,456-byte output,serial jobs,one attempt and stop on fault. No host configuration change is authorized by this workaround.\n').encode('utf-8'))

estimate = read(E+'carrand_completion_estimate_20261013_v5.json')
estimate['schema'] = 'carrand-completion-estimate-v6'
estimate['observed_utc'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
estimate['supersedes'] = ref(E+'carrand_completion_estimate_20261013_v5.json')
estimate['larger_progress'][0]['done'] = 130
estimate['small_regions']['status'] = 'Original small queue complete; delivery hold before Region121 step131, release record governs continuation.'
estimate['additional_texture_regions'].update(raw_contexts_verified=True, post_saddle_contexts_verified=True,
    context_cells=4297576, measured_spatial_gates_passed=35, unresolved_water_donor_regions=24,
    unresolved_whole_hill_contact_regions=[67,89], noise_and_global_group_operands_complete=False)
estimate['remaining'][0] = 'Finish the four larger erosion schedules and prepare/erode the59 added texture donor regions, retaining every checkpoint.'
estimate['preservation_catalogue'] = catalogue_path
estimate['runtime_note'] = 'Cooperative delivery hold before Region121 step131; metadata and preservation passed. Release record governs continuation.'
estimate['current_evidence'] = [ack_path, P+'carrand_system_contract_v113.json',
    controls['carrand_texture_raw_contexts_verified_v1']['path'], controls['carrand_texture_saddle_contexts_verified_v1']['path']]
estimate['known_large_steps_seconds_at_recent_rates'] = sum(
    (row['target']-row['done'])*row['recent_seconds_per_step'] for row in estimate['larger_progress'])
save(E+'carrand_completion_estimate_20261013_v6.json', estimate)
print(dict(contract=113, audit='SI-293', original_small_verified=63, verified_contexts=59,
    spatial_gates_passed=35, unresolved_water_regions=24, preserved_assets=4943, next_region=121, next_step=131))
