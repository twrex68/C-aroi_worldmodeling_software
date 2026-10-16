"""Publish the qualified native interface without claiming terminal terrain."""
import copy
import datetime
import os
import re
from prepare_carrand_region143_context_v3 import ROOT, P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held, CHAIN

identity = held('large_native_return_qualification_v1')
assert identity['next_task']['region'] == 121 and identity['next_task']['step'] == 211
summary_path = E+'carrand_large_native_return_qualification_summary_v1.json'
summary = read(summary_path)
assert summary['passed'] and summary['qualified_native_owned_cells'] == 6382162
assert summary['independent_return_checks'] == 68
for row in summary['regions']:
    for key in ('receipt', 'verification_receipt', 'candidate', 'verification'):
        assert ref(row[key]['path']) == row[key]
    proof = read(row['verification']['path'])
    assert proof['passed'] and proof['checkpoint_native_return_verified'] and not proof['raw_native_returns_verified']
metadata, _ = passed('carrand_large_return_metadata_v1')
preserved, _ = passed('carrand_bounded_preservation_v9')
catalogue = read(preserved['result']['control']['path'])
assert catalogue['passed'] and not catalogue['failures'] and catalogue['summary']['prior_assets_checked'] == 6938
flat = E+'carrand_data_preservation_v65.json'
with (ROOT/flat).open('xb') as stream:
    stream.write((ROOT/preserved['result']['control']['path']).read_bytes())
    stream.flush()
    os.fsync(stream.fileno())
old_path = P+'carrand_system_contract_v116.json'
old = read(old_path)
new = copy.deepcopy(old)
new['supersedes'] = ref(old_path)
new['status'] = 'All122 smaller-region raw growth/native returns remain complete. The full native-return interface for all four larger regions is now numerically qualified on their retained partial checkpoints, with68 independent checks and explicit rejection of premature completion. These diagnostics add no completed region. Region121 is210/600,143 is57/600,northern is31/300 and12 is2/300; chainv3 is held before211 pending committed delivery. Complete raw growth, terminal native returns, whole fits, terrain integration and hydrology remain.'
new['large_native_return_qualification_v117'] = dict(summary=ref(summary_path),
    source_layout_fix=ref(E+'carrand_large_native_layout_fix_v1.json'),
    assembly_plan=ref(E+'carrand_native_assembly_plan_v1.json'),
    qualified_owned_cells=6382162, complete_regions_added=0,
    completed_smaller_regions=122, completed_smaller_owned_cells=716394,
    raw_native_assembly_required_cells=7098556,
    metadata=metadata['result']['control'], preservation=ref(flat),
    terminal_producer=ref(T+'return_carrand_large_region_v2.py'),
    terminal_verifier=ref(T+'verify_carrand_large_native_return_v2.py'),
    profile_builder=ref(T+'prepare_carrand_large_native_return_v2.py'),
    boundary_ack=ref(CHAIN+'ACK_large_native_return_qualification_v1.json'), controller=identity,
    final_delivery_required=E+'carrand_large_return_delivery_v1.json',
    whole_fits_complete=False, terrain_complete=False, hydrology_complete=False)
new['next_work'][0] = 'After final metadata delivery and local commit, release only HOLD_large_native_return_qualification_v1 and continue Region121 at211. Finish the four original large schedules. At their terminal checkpoints use prepare_carrand_large_native_return_v2.py with purpose terminal_return, then independently verify; chain their previous-return proofs from the completed122-region batch. Refresh the assembly plan and run complete owned-native assembly plus its verifier. Continue original whole component/follower/stamp/texture fits and actual downstream terrain/hydrology stages. Qualification-mode arrays cannot substitute for completed terrain.'
new['next_work'][-1] = 'Catalogue65 retains all prior assets, four diagnostic native-return containers and Region121 checkpoints167–210. The failed Region143 attempt and explicit layout fix are preserved. Later live outputs require the next catalogue. All approved lake identities, inland grades, channels, Falls and islands remain fixed. Integrity verification is not an independent backup.'
for key in old:
    if key not in ('supersedes', 'status', 'next_work'):
        assert new[key] == old[key]
save(P+'carrand_system_contract_v117.json', new)
status = ('**Current Saral integration:** [Contract v117](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v117.json>) '
    'retains122 completed smaller-region raw surfaces and native returns. All four larger native-return interfaces now pass full-grid checkpoint qualification and68 independent checks; those diagnostics are explicitly incomplete. '
    'Region121 has completed210/600 steps; chainv3 is held before211 until its matching committed release. Whole fitting, integrated terrain, visual review and hydrology remain unfinished.')
for name in ('README.md', 'HANDOFF_CARRAND_PILOT.md', 'CARRAND_INPUT_CONTRACT.md', 'CARRAND_RELIEF_METHOD.md'):
    path = ROOT/'ChatGPT/world_model'/name
    text = path.read_bytes().decode('utf-8')
    text, count = re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*', lambda _:status, text)
    assert count == 1
    text = text.replace('[integrity catalogue v64]', '[integrity catalogue v65]').replace('/carrand_data_preservation_v64.json>) govern continuation', '/carrand_data_preservation_v65.json>) govern continuation')
    if name == 'HANDOFF_CARRAND_PILOT.md':
        followup = ('**Runtime follow-up:** Contract117/SI-298. Controller21708 / FILETIME134366516296682302 is held before Region121211. '
            'Four large native-return paths passed numerical qualification. Legacy bank-field absence is admitted only with every saved physical source tile proving no unintegrated land controls and fixed masks matching water plus islands. '
            'Final delivery/local commit precedes RELEASE_large_native_return_qualification_v1. Numerical inputs and policyv4 are unchanged; unfinished diagnostics cannot enter terminal assembly.')
        text, count = re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*', lambda _:followup, text)
        assert count == 1
    path.write_bytes(text.encode('utf-8'))
note = f'''

## SI-298: four large native-return paths numerically qualified; partial terrain excluded

The preceding goal turn completed and committed the59 added regions through full600-step erosion/native return, and staged complete ownership assembly. That was progress. The live controller then continued Region121 through210 and acknowledged HOLD_large_native_return_qualification_v1 before211. No numerical auxiliary jobs overlapped erosion.

The native-return consumer now handles each larger region's exact segmented float64 journal, original terminal float32 delivery, original Gaussian/linear native return, fixed-control restoration and ownership-only merge. It retains filtered, restored and assembled native surfaces separately. The northern legacy tiled source and current rectangular source are both bound to their original prepared ownership. Journal signature, full history, exact commit/blob binding, physical controls, every present shore minimum and complete fitting membership are checked. The qualifying checkpoints are northern31/300,121210/600,14357/600 and122/300. None is a completed regional surface.

The first143 return stopped before output because its source uses the earlier schema without saral_native_inner_bank or saral_native_land_target_m. Inspection found the same legacy case for12, plus12's preparation is linked through the original growth profile's driver_preparation prerequisite. V2 admits missing bank fields only on12/143, only when both are absent, only with every original physical source tile's no_unintegrated_land_controls check passing, and only when actual fixed equals water|island. These are72 and96 independently checked source tiles respectively. The original source verifier sampled every tile's current bank-contributor and valley-grade fields, so absence is not inferred merely from missing keys. Region12's prerequisite profile is bound to the immutable original growth receipt identity. No terrain, source field, checkpoint, growth arithmetic or resource policy changed. The failed worker/receipt, source-layout inventory and corrected sources are retained.

The four corrected/compatible runs and independent fresh-process checks pass. The independent verifier reads original source/preparation, reconstructs the dtype/filter/linear return without the producer's AST adapter, compares all three full native arrays, checks exact global indices, all fixed/held cells and all present floors, and evaluates positive stencils including every constrained cell. There are68 regional checks across6,382,162 distinct originally owned native cells. Per-region buffer counts are reported separately because buffers can overlap; their sum is not a unique physical-feature inventory.

Northern:2,383,909 owned cells,276,483 water cells,155 island cells and1,555 native floor constraints; minimum observed floor clearance11.0303955078125m at step31. Region121:1,051,769 owned cells,54,291 water cells and6,826 dry inner-bank cells; no native floor samples. Region143:1,399,172 owned cells and82,685 water cells, with no islands, inner-bank or native floor samples. Region12:1,547,312 owned cells,23,977 water cells,155 island cells and27 native floor constraints; minimum observed floor clearance108.3203125m at step2. These margins describe the checked partial states, not future terminal terrain or hydraulic adequacy. The largest observed job peak is900,505,600bytes; each bounded receipt ends with zero active processes.

Purpose is explicit. Terminal mode requires completed_steps==inherited_total_steps and raw_growth_complete before any array access. Qualification mode preserves all numerical diagnostics but sets raw_native_return_complete and raw_native_returns_verified false. The admission harness executes the actual terminal worker body against each incomplete checkpoint and confirms rejection at its terminal gate before numerical access. It also feeds each actual diagnostic proof to the assembly planner and confirms rejection. No new completed region is added:122 smaller regions/716,394 owned cells remain completed, and four larger regions/6,382,162 owned cells remain pending terminal schedules. The whole target ownership is7,098,556 cells.

Catalogue65 verifies{catalogue['summary']['asset_count']} assets/{catalogue['summary']['bytes']} bytes, including all6,938 prior assets, original inputs, four diagnostic native-return containers and the newer Region121 states through210. Every input/array and failed attempt is preserved. Final metadata delivery/local commit precedes exact release before211. Next: finish original large erosion, produce and independently verify actual terminal native returns, regenerate the complete assembly plan, run bounded assembly and verification, then whole fits, receiving-water carving, downstream integration, author review and hydrology/reuse proofs. The goal remains active; no numerical or visual terrain completion is implied.
'''
with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('ab') as stream:
    stream.write(note.encode('utf-8'))
with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('ab') as stream:
    stream.write(('\n\n## 16 October: large native-return qualification\n\nContract117/SI-298. Four full native-return paths qualified on preserved partial checkpoints, with68 independent checks. Region143 legacy-schema failure is retained and corrected by evidence-backed absence handling; Region12 original prerequisite binding is preserved. No diagnostic may enter completed terrain assembly. All122 smaller regions remain complete; four larger schedules remain. Chainv3 held before211; final delivery/commit precedes matching release. Policyv4 unchanged; catalogue65 preserves every asset.\n').encode('utf-8'))
estimate = read(E+'carrand_completion_estimate_20261016_v3.json')
estimate.update(schema='carrand-completion-estimate-v10', supersedes=ref(E+'carrand_completion_estimate_20261016_v3.json'),
    observed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
estimate['larger_progress'][0]['done'] = 210
estimate['large_native_return_qualification'] = dict(regions=4, native_owned_cells=6382162, terminal_returns_complete=False,
    summary=ref(summary_path), explicit_incomplete_admission_rejection_verified=True)
estimate['runtime_note'] = 'Chainv3 completed Region121210, then held before211 for the native-return qualification milestone. Matching committed release governs continuation. Four large terminal schedules remain; all122 smaller regions are complete.'
estimate['preservation_catalogue'] = flat
estimate['current_evidence'] = [P+'carrand_system_contract_v117.json', summary_path, CHAIN+'ACK_large_native_return_qualification_v1.json']
estimate['known_large_steps_seconds_at_recent_rates'] = sum((r['target']-r['done'])*r['recent_seconds_per_step'] for r in estimate['larger_progress'])
save(E+'carrand_completion_estimate_20261016_v4.json', estimate)

# Reuse the proven commit/release sequence, with a new exact milestone and gate.
helper = (ROOT/(T+'commit_carrand_texture_growth_v1.py')).read_text(encoding='utf-8')
for a,b in (
    ('texture_working_growth_v1','large_native_return_qualification_v1'),
    ('texture_growth_delivery_v1','large_return_delivery_v1'),
    ('carrand_completion_estimate_20261016_v3.json','carrand_completion_estimate_20261016_v4.json'),
    ('carrand_system_contract_v116.json','carrand_system_contract_v117.json'),
    ('commit_carrand_texture_growth_v1.py','commit_carrand_large_return_v1.py'),
    ("ack['next_task']['step'] == 167", "ack['next_task']['step'] == 211"),
    ('next_step=167','next_step=211'),
    ('Complete Carrand additional600-step growth and verify native returns','Qualify all four Carrand large native-return interfaces'),
    ('Resume Carrand large growth at step167 after additional-region completion','Resume Carrand erosion at step211 after native-return qualification')):
    assert a in helper, a
    helper = helper.replace(a,b)
start = helper.index("reason='All59 additional regions")
end = helper.index("'))", start)+2
helper = helper[:start]+"reason='All four large native-return paths passed full checkpoint qualification and independent verification; incomplete diagnostics are rejected by terminal and assembly gates. Catalogue65 preserves all assets, failure and fix. Resume unchanged erosion at211; whole terrain and hydrology remain incomplete.')"+helper[end:]
compile(helper, 'commit_carrand_large_return_v1.py', 'exec')
with (ROOT/(T+'commit_carrand_large_return_v1.py')).open('x', encoding='utf-8', newline='\n') as stream:
    stream.write(helper)
print(dict(contract=117, audit='SI-298', assets=catalogue['summary']['asset_count'], next_step=211,
    native_interface_qualified_regions=4, newly_completed_regions=0))
