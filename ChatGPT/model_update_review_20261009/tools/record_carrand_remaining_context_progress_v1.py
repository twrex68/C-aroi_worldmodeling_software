"""Retain separate region context, noise operands and all growth checkpoints."""
import argparse
import ast
import copy
from datetime import datetime, timezone
import json
import re
import subprocess
from prepare_carrand_region143_context_v3 import ROOT, P, E, T, read, ref, save
from record_carrand_time_and_context_progress_v1 import job
from record_carrand_region121_saddle_progress_v1 import DOCS
from record_carrand_region121_growth_progress_v1 import check_chains
from prepare_carrand_region143_noise_v2 import NAMES
from launch_carrand_scoped_worker_v5 import bound

CHAIN = E+'carrand_region121_growth_chain_v1/'
TOOLS = ('inspect_carrand_fit_region_preparation_v3.py', 'inspect_carrand_remaining_preparation_v1.py',
    'prepare_carrand_remaining_context_v1.py', 'prepare_carrand_remaining_context_v2.py',
    'rebatch_carrand_remaining_context_v1.py', 'prepare_carrand_context_batches_v1.py',
    'prepare_carrand_remaining_context_survey_v1.py', 'survey_carrand_remaining_context_v1.py',
    'carrand_small_region_context_v1.py', 'verify_carrand_fit_region_context_v5.py',
    'inspect_carrand_remaining_driver_requirements_v1.py', 'prepare_carrand_remaining_requirements_v1.py',
    'build_carrand_remaining_noise_v1.py', 'prepare_carrand_remaining_noise_v1.py',
    'prepare_carrand_remaining_water_v1.py', 'complete_carrand_fit_region_water_donors_v3.py',
    'verify_carrand_small_water_donors_v1.py', 'run_carrand_remaining_water_v1.py',
    'prepare_carrand_remaining_water_v2.py', 'complete_carrand_fit_region_water_donors_v4.py', 'run_carrand_remaining_water_v2.py',
    'close_carrand_remaining_context_v1.py',
    'record_carrand_remaining_context_progress_v1.py')
STEMS = ['carrand_remaining_preparation_support_v1','carrand_remaining_context_batches_v1']
STEMS += ['carrand_remaining_context_part_%02d_v1' % i for i in range(1,13)]
STEMS += ['carrand_remaining_context_survey_v1','carrand_remaining_driver_requirements_v1']
STEMS += ['carrand_remaining_noise_'+n+'_v1' for n in NAMES]
STEMS += ['carrand_remaining_water_donors_v1','carrand_remaining_water_donors_v2','carrand_remaining_water_verified_v2','carrand_remaining_context_closed_v1']
STEMS += ['carrand_fit_region_121_segment_%03d_v1' % i for i in range(24,42)]


def record():
    jobs = [job(s) for s in STEMS]
    assert [s for s,r in zip(STEMS,jobs) if not r['passed']] == ['carrand_remaining_water_donors_v1']
    by_name = dict(zip(STEMS, jobs))
    survey = read(by_name['carrand_remaining_context_survey_v1']['control']['path'])
    requirements = read(by_name['carrand_remaining_driver_requirements_v1']['control']['path'])
    closed = read(by_name['carrand_remaining_context_closed_v1']['control']['path'])
    water = read(by_name['carrand_remaining_water_verified_v2']['control']['path'])
    assert closed['passed'] and all(closed['checks'].values()) and len(closed['regions']) == 63
    noises = [read(by_name['carrand_remaining_noise_'+n+'_v1']['control']['path']) for n in NAMES]
    assert len(survey['regions']) == 63 and all(len(n['regions']) == 63 for n in noises)
    pres = read(E+'carrand_data_preservation_v48.json'); assert pres['passed']
    ack = read(CHAIN+'ACK_carrand_remaining_context_v1.json')
    assert ack['next_step'] == 42 and not ack['worker_active'] and ack['hold'] == ref(CHAIN+'HOLD_carrand_remaining_context_v1.json')
    check_chains()
    progress = dict(schema='carrand-remaining-context-progress-v1', written_utc=datetime.now(timezone.utc).isoformat(), jobs=jobs,
        previous_goal_turn_classification='The preceding user status turn was status-only. This continuation revalidated all completed export receipts and actual live held processes, then ran the next available numerical verification.',
        context=dict(control=by_name['carrand_remaining_context_survey_v1']['control'], regions=63,
            context_cells=survey['cells'], ring_cells=survey['ring_cells'], exported_tiles=370, export_parts=12,
            checks=survey['total_checks'], passed_checks=survey['passed_checks'],
            all_context_closure_gates_passed=survey['all_context_closure_gates_passed'], unresolved_regions=survey['unresolved_context_regions']),
        requirements=dict(control=by_name['carrand_remaining_driver_requirements_v1']['control'],
            all_satisfied=requirements['all_preparation_requirements_satisfied'], unresolved_regions=requirements['unresolved_regions']),
        completed_context=dict(control=by_name['carrand_remaining_context_closed_v1']['control'],
            all63_ready_for_native_preparation=True, completion_checks=len(closed['checks']),
            extended_water_regions=[104,106,115], water_verification=by_name['carrand_remaining_water_verified_v2']['control'],
            independent_water_checks=sum(r['checks'] for r in water['regions']), original_failed_local_proofs_retained=True),
        noise=dict(controls=[by_name['carrand_remaining_noise_'+n+'_v1']['control'] for n in NAMES],
            full_sheet_recipes=11, separate_region_containers=693,
            output_array_bytes=sum(n['output_array_bytes'] for n in noises),
            original_global_values_and_moments_exact=True, family_k_individual_clipping=False),
        preservation=dict(catalogue=ref(E+'carrand_data_preservation_v48.json'), **pres['summary'],
            stable_region121_step=41, stable_region143_step=57, stable_northern_step=31, stable_region12_step=2,
            independent_backup_verified=False),
        continuation=dict(controller_pid=40604, creation_filetime=134363406031906880, hold=ack['hold'], next_step=42,
            release_only_after_delivery=True, parents_remain_held=True,
            next='All measured context and preparation dependencies are closed. Execute original driver preparation, working-grid branches and inherited growth for all63 separate regions. Whole fits and later terrain stages remain.'),
        no_new_native_fault=True, new_author_decision_needed=False, full_driver_prepared=False,
        terrain_complete=False, hydrology_complete=False)
    dest = E+'carrand_remaining_context_progress_v1.json'; save(dest, progress)
    old_path = P+'carrand_system_contract_v97.json'; old = read(old_path); new = copy.deepcopy(old)
    new.update(supersedes=ref(old_path), remaining_context_progress_v98=ref(dest),
        status='All63 remaining regions have complete verified context and original global-noise operands. Three incomplete local water searches are independently repaired without changing terrain or ownership. Original native preparation and growth remain. Region121 resumes42 after delivery; Region143 remains57 and northern31. Catalogue v48 retains all arrays.')
    new['data_retention']['previous_audit'] = old['data_retention']['audit']
    new['data_retention']['audit'] = progress['preservation']['catalogue']
    new['next_work'][0] = 'After stable delivery release only the exact HOLD_carrand_remaining_context_v1 for Region121 controller40604 to resume42. Its completion at600 releases Region143 at58; regional completion releases northern at32. Do not manually release either parent. Read remaining_context_progress_v98 and the complete-context manifest: all63 separate regions are ready for original native preparation, with exact noise operands and independent extended-water proofs for104/106/115. Run actual preparation, working-grid geometry/resampling, growth and whole fits. Region12 remains2/300.'
    new['next_work'][-1] = 'Catalogue v48 preserves all prior1956 assets and both original inputs unchanged, new context and noise arrays, and Region121 steps24–41. All attempts remain retained. Later live outputs require a fresh catalogue. No independent backup or terrain completion is claimed.'
    save(P+'carrand_system_contract_v98.json', new)
    status = '**Current Saral integration:** [Contract v98](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v98.json>) binds complete verified context for all 63 remaining source regions and 11 original whole-sheet noise recipes saved separately for each. Three incomplete local water searches are now independently repaired without changing source terrain or ownership. Original driver preparation, working-grid geometry, growth and whole fits remain. Region 121 resumes at 42 after delivery; Region 143 stays at 57 and northern at 31. Catalogue v48 preserves all evidence. Final terrain integration, review and hydrology remain.'
    runtime = '**Runtime follow-up:** Contract v98 / SI-259–263. Region 121 controller 40604 (FILETIME 134363406031906880) is held at 41/600 by HOLD_carrand_remaining_context_v1; release only that exact hold after delivery to resume 42. Parent Region 143 controller 4500 remains held at 57; northern 28784 remains held at 31. Child success at600 releases regional; regional success at600 releases northern. Verify actual process identities and newest results/releases before acting. Next read the context survey and driver-requirements inventory for all63 smaller regions, then prepare with the saved exact global-noise operands. Keep serial 1,800-second / four-core / 12 decimal GB / 256 MiB policy and no automatic retry.'
    for name in DOCS[:4]:
        path = ROOT/'ChatGPT/world_model'/name
        with path.open(encoding='utf-8', newline='') as f: text = f.read()
        text, count = re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*', status, text); assert count == 1
        text = re.sub(r'\[integrity catalogue v\d+\]\(<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_data_preservation_v\d+\.json>\)',
            '[integrity catalogue v48](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_data_preservation_v48.json>)', text)
        if name == 'HANDOFF_CARRAND_PILOT.md':
            text, count = re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*', runtime, text); assert count == 1
        with path.open('w', encoding='utf-8', newline='') as f: f.write(text)
    audit = f'''

## SI-259: complete driver context for all remaining source regions

The previous user-facing turn answered a status question and did not change authoritative terrain state. This continuation revalidated the 12 successful export receipts and the actual live held controllers before running the independent survey. Region121 had advanced to41/600 before its checkpoint-boundary hold; no numerical worker was interrupted. Read-only navigation encountered two absent guessed historical preparation filenames; actual file inventories resolved the paths and no data was changed by those misses.

The actual original grouping and 24-cell tile buffers require {survey['ring_cells']:,} additional context cells across the63 regions. All370 ring tiles were exported with the unchanged complete physical/source reader. Rebatching changed only the schedule from47 groups of at most8 tiles to12 groups of at most32: tile IDs, order, bounds, cell counts and source equations were checked unchanged. It reduces repeated source loading while retaining streaming export and the approved limits.

## SI-260: independent context arithmetic and nonlocal closure

The survey replays every ring's source arithmetic, registered datum and exact native bank/valley controls. It checks saved routing, distinct lake identities, ownership, finite Gaussian support, nearest water/clock support and complete intersecting stamp components. Whole-sheet stamp density is evaluated from the original classes and normalized by its original global maximum; the cached field is reused read-only across regions.

There are {survey['passed_checks']:,} passing checks of {survey['total_checks']:,}; all context closure gates passed = {survey['all_context_closure_gates_passed']}. Explicit unresolved regions: {json.dumps(survey['unresolved_context_regions'])}. Survey success does not relabel failed nonlocal gates: each region keeps its exact result and any failure blocks actual preparation.

The three failures are regions104/106/115, solely their nearest-water support. Each receives the established384-cell water-only extension, sampling current physical water and preserving dry islands and inner banks. Independent replay changes the batching, checks every external cell, uses a KD-tree to verify nearest distances, and additionally reproduces EDT coordinates including ties. All {sum(r['checks'] for r in water['regions'])} independent water checks pass. The composite manifest passes {len(closed['checks'])} checks and binds every resolved dependency for all63 regions. It retains the original failed local proofs rather than overwriting them.

The first water-extension attempt is retained as failed:104/106 passed, while115 had222 unproven conservative queries and minimum clearance -15.002cells. The diagnosed v2 correction increases only115's search from384 to448cells; the other two searches are reused unchanged. Both the builder and independent checker preserve this distinction. This is an explicit support repair after inspection, not an automatic retry or altered terrain recipe.

## SI-261: original preparation requirements measured

The follow-up inventory measures local transient-upland presence, original noise-call predicates and complete type3 island groups needed for their global uplift maxima. These are actual full-context/core predicates. All measured preparation requirements satisfied = {requirements['all_preparation_requirements_satisfied']}; unresolved: {json.dumps(requirements['unresolved_regions'])}. A locally empty transient domain or missing island maximum cannot silently be treated as a valid cropped version of the global recipe.

The original inventory's only unmet requirements were those same three water checks; its transient and island-group requirements pass in every region. The independent water repairs and composite manifest close these dependencies. All63 regions are now admitted to original native preparation; that numerical stage has not yet run.

## SI-262: all original noise operands preserved by region

Eleven bounded serial jobs evaluate the original full-sheet seeded noise fields once each. Every full-field hash and float32 mean/standard deviation equals the earlier preserved original calculation. Each job saves raw and normalized arrays for each of the63 contexts, checks every actual overlap against Region143's retained arrays, and reads the saved arrays back exactly. Family-K inputs remain unclipped until their original weighted combination in the driver. All693 new per-region containers total {progress['noise']['output_array_bytes']:,} bytes. These are preparation operands, not grown terrain or completed fitting.

## SI-263: preservation and continuation

Catalogue v48 verifies {pres['summary']['asset_count']:,} assets / {pres['summary']['bytes']:,} bytes, with all1,956 prior assets and both original inputs unchanged. It includes all new context/geometry/noise arrays and Region121 checkpoints24–41. No new native fault or automatic retry occurred. Integrity verification is not an independent backup. After committed delivery release only the exact remaining-context hold to resume Region121 at42. Its two parent holds remain in place. Continue original driver preparation and growth, then51 whole fitting groups, later carving/stages/joins, visual review and hydrology. No new author decision is required for this milestone.
'''
    with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('a', encoding='utf-8', newline='') as f: f.write(audit)
    with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('a', encoding='utf-8', newline='') as f:
        f.write('\n\n## 13 October: complete smaller-region context and noise operands\n\nContract v98 / SI-259–263. All63 context surveys, original preparation requirements and eleven full-sheet noise recipes are retained. See exact gate results before preparation. Region121 is held41; release only remaining_context_v1 after delivery to resume42. Parent holds remain. Catalogue v48 covers every new array and checkpoint.\n')
    print(json.dumps(dict(passed=True, contract='v98', context_checks=survey['passed_checks'], assets=pres['summary']['asset_count'])))


def delivery():
    old = read(P+'carrand_system_contract_v97.json'); new = read(P+'carrand_system_contract_v98.json')
    for k in old.keys()-{'status','supersedes','next_work','data_retention'}:
        assert old[k] == new[k], k
    progress = read(new['remaining_context_progress_v98']['path']); catalogue = read(new['data_retention']['audit']['path'])
    for r in [*catalogue['assets'], *catalogue['original_inputs']]: bound(r)
    check_chains()
    fresh = set(subprocess.check_output(['git','-c','core.quotepath=false','ls-files','--others','--exclude-standard'], cwd=ROOT, text=True, encoding='utf-8').splitlines())
    files = {T+n for n in TOOLS} | {'ChatGPT/world_model/'+n for n in DOCS}
    files |= {P+'carrand_system_contract_v98.json', E+'carrand_remaining_context_progress_v1.json', E+'carrand_data_preservation_v48.json'}
    for row in progress['jobs']:
        bound(row['receipt']); rp = row['receipt']['path']; files.add(rp); stem = (ROOT/rp).stem
        for suffix in ('.json','_dependencies.json'):
            p = P+stem+suffix
            if (ROOT/p).is_file(): files.add(p)
        for path in (ROOT/E/(stem+'.work')).rglob('*'):
            q = path.relative_to(ROOT).as_posix()
            if path.is_file() and q in fresh: files.add(q)
        for snap in read(E+stem+'.work/start.json')['snapshots']:
            q = (ROOT/snap['stored']).relative_to(ROOT).as_posix()
            if q in fresh: files.add(q)
    for q in fresh:
        if q.startswith(CHAIN) and q.endswith('.json'):
            name = q.rsplit('/',1)[-1]
            if name.startswith(('HOLD_','ACK_')) or (name.startswith('STEP_') and int(name.split('_')[1]) <= 41): files.add(q)
    dest = E+'carrand_remaining_context_delivery_v1.json'; files.add(dest); count = 0
    for p in sorted(files-{dest}):
        path = ROOT/p
        assert path.is_file() and path.suffix.lower() not in ('.npz','.npy','.bin','.png','.jpg'), p
        if path.suffix == '.py': ast.parse(path.read_text(encoding='utf-8-sig'), filename=p); count += 1
        if path.suffix == '.json': read(p)
    save(dest, dict(passed=True, contract=ref(P+'carrand_system_contract_v98.json'), progress=new['remaining_context_progress_v98'],
        assets_reverified=catalogue['summary']['asset_count'], python_sources_parsed=count, files_to_stage=sorted(files),
        scope='All63 context surveys, original noise operands and Region121 checkpoints24–41. Active mutable controller logs excluded.'))
    print(json.dumps(dict(passed=True, files=len(files), python_sources_parsed=count)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('stage', choices=['record','delivery'])
    record() if parser.parse_args().stage == 'record' else delivery()
