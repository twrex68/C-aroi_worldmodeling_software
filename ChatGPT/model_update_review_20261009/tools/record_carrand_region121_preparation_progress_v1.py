"""Preserve complete Region 121 context, nonlocal operands and native driver."""
import argparse
import ast
import copy
from datetime import datetime, timezone
import json
import re
import subprocess
from prepare_carrand_region143_context_v3 import ROOT, P, E, T, read, ref, save
from prepare_carrand_region143_noise_v2 import NAMES
from record_carrand_time_and_context_progress_v1 import job
from record_carrand_region121_saddle_progress_v1 import DOCS, live_sources
from launch_carrand_scoped_worker_v5 import bound

TOOLS = ('carrand_native_land_priority_v2.py', 'carrand_fit_region_land_context_v1.py',
    'make_carrand_region121_context_v1.py', 'verify_carrand_context_land_v1.py', 'verify_carrand_context_land_v2.py',
    'prepare_carrand_region121_context_v1.py', 'export_carrand_preparation_context_v4.py',
    'carrand_fit_region_context_reader_v3.py', 'verify_carrand_fit_region_context_v3.py', 'verify_carrand_fit_region_context_v4.py',
    'prepare_carrand_region121_donors_v1.py', 'complete_carrand_region121_donors_v1.py', 'verify_carrand_region121_donors_v1.py',
    'prepare_carrand_region121_driver_v1.py', 'carrand_fit_region_native_preparation_v3.py',
    'build_carrand_fit_region_preparation_v3.py', 'verify_carrand_fit_region_preparation_v3.py',
    'carrand_preparation_noise_contract_v1.py', 'record_carrand_region121_preparation_progress_v1.py')
STEMS = ['carrand_fit_region_121_context_part_%02d_v1' % i for i in range(1, 7)]
STEMS += ['carrand_fit_region_121_context_verified_v%d' % i for i in range(1, 4)]
STEMS += ['carrand_fit_region_121_donors_v1', 'carrand_fit_region_121_donors_verified_v1']
STEMS += ['carrand_fit_region_121_noise_'+n+'_v1' for n in NAMES]
STEMS += ['carrand_fit_region_121_preparation_part_1_v1', 'carrand_fit_region_121_preparation_part_2_v1', 'carrand_fit_region_121_preparation_verified_v1']
STEMS += ['carrand_fit_region_143_segment_%03d_v2' % i for i in range(23, 42)]


def record():
    jobs = [job(s) for s in STEMS]
    assert [i for i, j in enumerate(jobs) if not j['passed']] == [6, 7, 8]
    context = read(jobs[8]['control']['path']); donors = read(jobs[9]['control']['path'])
    donor_check = read(jobs[10]['control']['path']); prep = read(jobs[24]['control']['path'])
    primary = read(jobs[22]['control']['path']); secondary = read(jobs[23]['control']['path'])
    assert [k for k, v in context['checks'].items() if not v] == ['all_needed_fjord_water_donors_inside_complete_context', 'all_tile_stamp_clock_donors_complete']
    assert donors['water_unproven_cells'] == donors['actual_clock_unproven_cells'] == 0
    assert donor_check['passed'] and prep['passed'] and prep['full_driver_prepared']
    assert prep['owned_cells'] == 1051769 and prep['inherited_tile_steps'] == 600
    pres = read(E+'carrand_data_preservation_v44.json'); assert pres['passed']
    ack = read(E+'carrand_region143_growth_chain_v1/ACK_carrand_region121_context_v1.json')
    assert ack['next_step'] == 42 and not ack['worker_active']
    live_sources()
    progress = dict(schema='carrand-region121-preparation-progress-v1', written_utc=datetime.now(timezone.utc).isoformat(),
        previous_goal_turn_classification='progress: v93 retained and committed all held-pass effects; exact regional release succeeded and growth continued.',
        jobs=jobs, context=dict(control=jobs[8]['control'], cells=context['cells'], ring_cells=context['ring_cells'],
            checks=len(context['checks']), direct_passes=sum(context['checks'].values()), land_controls=context['land_controls'],
            donor_only_failures_resolved_by=jobs[10]['control'], all_native_bank_targets_unchanged=True,
            all_native_valley_targets_unchanged=True, original_source_carry_equations_verified=True),
        nonlocal_operands=dict(control=jobs[9]['control'], verification=jobs[10]['control'], checks=len(donor_check['checks']),
            water_queries=donors['water_needed_cells'], clock_queries=donors['actual_clock_cells'],
            extra_sampled_cells=donors['extra_sampled_cells'], water_support_bbox=donors['water_support_bbox'],
            missing_water=donors['water_unproven_cells'], missing_clocks=donors['actual_clock_unproven_cells']),
        native_preparation=dict(primary=jobs[22]['control'], secondary=jobs[23]['control'], verification=jobs[24]['control'],
            checks=len(prep['checks']), native_bbox=prep['native_bbox'], native_shape=prep['native_shape'],
            source_cells=prep['source_cells'], owned_cells=prep['owned_cells'], inherited_tile_steps=prep['inherited_tile_steps'],
            fixed_inner_bank_cells=prep['fixed_inner_bank_cells'], fixed_water_cells=prep['fixed_water_cells'], fixed_island_cells=prep['fixed_island_cells'],
            noise_calls=primary['noise_calls'], noise_operands_retained=len(NAMES),
            original_d47_arithmetic_preserved=True, exact_primary_replay=True, bank_valley_targets_and_masks_retained=True,
            full_driver_prepared=True, fine_grid_geometry_complete=False, erosion_started=False),
        preservation=dict(catalogue=ref(E+'carrand_data_preservation_v44.json'), **pres['summary'],
            stable_region143_step=41, stable_northern_step=31, stable_region12_step=2, independent_backup_verified=False),
        continuation=dict(controller_pid=4500, creation_filetime=134363345526766463, hold=ack['hold'], next_step=42,
            northern_remains_held=True, release_only_after_delivery=True,
            region121_next='Actual original fine-grid geometry and native-to-working resampling, including fixed inner banks and full source masks; bounded complete-region growth/checkpoint proof, then all 600 inherited raw steps and whole fits.'),
        no_new_native_fault=True, new_author_decision_needed=False, terrain_complete=False, hydrology_complete=False)
    dest = E+'carrand_region121_preparation_progress_v1.json'; save(dest, progress)
    oldpath = P+'carrand_system_contract_v93.json'; old = read(oldpath); new = copy.deepcopy(old)
    new.update(supersedes=ref(oldpath), region121_preparation_progress_v94=ref(dest),
        status='Complete Region 121 context, approved native land priority, nonlocal operands and original native driver preparation independently verified. Fine-grid geometry, resampling, erosion and fitting remain. Region 143 preserved through step 41; resume 42 after delivery. Northern stays held at 31 and Region 12 at 2. Final terrain and hydrology remain unfinished.')
    new['data_retention']['previous_audit'] = old['data_retention']['audit']; new['data_retention']['audit'] = progress['preservation']['catalogue']
    new['next_work'][0] = ('Release only HOLD_carrand_region121_context_v1 after delivery so existing Region 143 controller 4500 resumes at 42/600. '
        'Northern controller 28784 stays held at 31/300 until Region 143 completes. Region 12 remains 2/300. Region 121 native preparation is now verified: '
        'use its new reader with explicit fixed-bank routing and retained native bank/valley targets, never the older water/island-only context reader. '
        'Prove original actual fine-grid geometry/resampling and complete-region growth/checkpoint continuation, then all 600 original steps and whole fits. '
        'Use cooperative boundary holds for other numerical jobs; all computation remains serial, bounded and single attempt.')
    new['next_work'][-1] = ('Catalogue v44 preserves all attempts and stable arrays through Region 143 41, northern 31 and Region 12 2. '
        'Three context-verification failures remain immutable: two metadata errors, then two genuine nonlocal-support gates resolved by separate expanded and independent donor proofs. '
        'All eleven original noise operands are retained although this recipe calls five. Later arrays require a fresh catalogue; independent backup and prior native-fault causes remain unverified.')
    save(P+'carrand_system_contract_v94.json', new)
    status = ('**Current Saral integration:** [Contract v94](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v94.json>) '
        'binds Region 121 complete native driver preparation with 1,051,769 owned cells. Its 4,035,266-cell context preserves 21,781 bank targets and all 1,062 valley targets; '
        'expanded water/clock support and both preparation halves pass independent checks. Fixed inner-bank protection and source targets are retained. '
        'Region 143 is preserved through 41/600 and resumes at 42 after delivery; northern stays 31/300 and Region 12 2/300. Catalogue v44 preserves every attempt. '
        'Actual fine-grid geometry/resampling, Region 121 erosion, remaining growth/fits, terrain integration, review and hydrology remain.')
    for name in DOCS[:4]:
        path = ROOT/'ChatGPT/world_model'/name
        with path.open(encoding='utf-8', newline='') as f: text = f.read()
        text, count = re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*', status, text); assert count == 1
        text = re.sub(r'\[integrity catalogue v\d+\]\(<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_data_preservation_v\d+\.json>\)',
            '[integrity catalogue v44](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_data_preservation_v44.json>)', text)
        if name == 'HANDOFF_CARRAND_PILOT.md':
            runtime = ('**Runtime follow-up:** Contract v94 / SI-241-246. Regional controller 4500 (creation FILETIME 134363345526766463) is held at 41/600 for delivery. '
                'Release only HOLD_carrand_region121_context_v1 afterward to resume 42. Northern controller 28784 remains held at 31; regional completion alone releases it. '
                'Inspect actual identities and newest release/receipt records before acting. Region 121 full native preparation passes, with fixed bank masks and float64 source targets retained. '
                'Next prove actual fine-grid geometry/resampling and complete-region growth/recovery. Use context reader v3 and native preparation v3; the old context reader drops outer fixed-bank protection. '
                'All six saddle effects and source correction companion remain bound. Policy v4 remains 1800 seconds / four cores / 12 decimal GB / 256 MiB per serial job, no automatic retry. Catalogue v44 covers regional step 41.')
            text, count = re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*', runtime, text); assert count == 1
        with path.open('w', encoding='utf-8', newline='') as f: f.write(text)
    audit = f'''

## SI-241: complete native targets and fixed-bank context routing

The previous goal turn was progress: v93 committed all held-pass proofs and successfully resumed the existing regional controller. It advanced to 41/600 before acknowledging this turn's cooperative hold at 42. Northern remains held at 31/300; Region 12 remains 2/300. No worker was interrupted.

Code inspection found the older context assembler recomputed routing from water and islands only, losing fixed inner-bank flags in a newly added context ring. New land-context v1 and post-saddle reader v3 preserve explicit saved routing, fixed-bank masks and exact native targets. NativeLandPriority v2 takes the complete approved bank/valley packs and reuses the verified absolute-carry arithmetic. All six context exports pass. Their 44 tiles add exactly 705,472 cells; the complete buffer is 4,035,266 cells. No approved target or original source array was overwritten.

## SI-242: preserved reference-metadata failures and independent full context check

Verification v1 stopped before array reads because two inherited native-control references omitted byte counts required by strict binding. Profile v2 adds checked sizes but then finds the inherited partition is also a hash-only reference. Verification v3 uses the existing partition's recorded SHA256 before cropping and retains both previous failed receipts/source snapshots. No numerical source was regenerated and no guard was bypassed. Read-only navigation also found several guessed historical helper/log names absent; subsequent navigation used the actual file inventory.

The completed context check passes 1,168 of 1,170 gates. All land, source and routing checks pass: 21,781 bank targets, 1,062 valley targets, 8,571 fixed inner banks, original absolute source equations, relative fields, distinct lake IDs, full stamp components and unchanged saddle data. The ring adds 3,857 bank targets, 1,645 inner banks and 283 wet cells. Maximum original float32 working-height rounding remains 0.061 mm; authoritative float64 targets remain exact. The two remaining gates concern nonlocal water and stamp clocks, not terrain geometry or approval.

## SI-243: exact expanded nonlocal support closes both outstanding gates

The donor pass samples 3,711,744 additional surrounding cells, finding 18,129 current water cells. The search box is [1104, 4214, 863, 3354]. Every actual dry inner bank and island is excluded from the water mask. All 369 needed water donors are strictly inside complete support, with at least 262.614 pixels clearance from possible omitted water. All 88,276 actual clock queries have proven internal nearest upland donors; the minimum squared-distance advantage over any possible outside donor is 9,209 pixels squared. All 132,045 tested stamp cells also have complete nearest support.

The independent whole-sheet proof passes {len(donor_check['checks'])} checks: separately computed external distances, complete stamp-component touch predicates, actual clock masks, differently batched physical-water replay and independently measured nearest water distances. Both missing counts are zero. The context's failed receipt stays failed; its two specific outstanding dependencies are resolved by these new, explicitly bound passing records.

## SI-244: original noise operands and complete native driver preparation

Eleven original full-sheet noise operands are preserved with original float32 global moments and the original family-K clipping order. The native driver calls five in this context: {', '.join(primary['noise_calls'])}. Inspection identified an inherited verifier assumption requiring all eleven calls regardless of the actual source masks. Before executing the new preparation verifier, its expectation was changed to derive calls from the original bound constants, inherited flags and eligible cell masks. Unused fields remain preserved; no roughness is added where the original recipe skips it.

Both native preparation halves pass the original D47 arithmetic on certified complete support. The second independently replays all six primary fields exactly. Extra secondary arrays retain native bank/valley masks, float64 targets/reference and inner-bank mask for downstream geometry. The fresh preparation verifier passes {len(prep['checks'])} checks, including exact values and routing on all {prep['fixed_inner_bank_cells']:,} core inner banks. The actual core is {prep['native_shape'][0]} by {prep['native_shape'][1]} ({prep['source_cells']:,} cells), with {prep['owned_cells']:,} movable cells and {prep['fixed_water_cells']:,} fixed wet cells. Original step selection requires {prep['inherited_tile_steps']} raw growth steps. This completes native preparation, not fine-grid resampling, erosion or whole fits.

## SI-245: preservation and runtime accounting

Catalogue v44 retains {pres['summary']['asset_count']:,} assets / {pres['summary']['bytes']:,} bytes and verifies every previous v43 asset unchanged. All exports, failed attempts, corrected verification, nonlocal search arrays, noise fields, both prepared payloads and regional checkpoints 23-41 retain receipts and immutable configuration/source identities. No new native fault or automatic retry occurred; all jobs were serial under the unchanged four-core / 12 decimal GB / 256 MiB / 1,800-second policy. Independent backup is not verified.

## SI-246: continuation at the actual working-grid boundary

After delivery release only the exact regional context hold, so existing controller 4500 resumes at 42. Do not release northern directly. Region 121 next needs original actual fine-grid geometry and resampling with its explicit fixed native banks, native/fine floor and routing proof, bounded full-region growth/checkpoint recovery, all 600 inherited steps and whole fitting. Preserve the new bank/valley arrays through that path; do not return to the old water/island-only context assembler. Final terrain stages/joins, author plates and hydrology remain incomplete. No new author decision is required here.
'''
    with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('a', encoding='utf-8', newline='') as f: f.write(audit)
    with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('a', encoding='utf-8', newline='') as f:
        f.write('\n\n## 12 October: Region 121 full native preparation verified\n\nContract v94 / SI-241-246: complete context, expanded nonlocal operands and original D47 preparation pass. Retain explicit bank protection and float64 native targets in context reader v3 and preparation v3. Region 143 is held at 41/600; release only carrand_region121_context_v1 after delivery to resume 42. Northern remains 31/300; Region 12 remains 2/300. Catalogue v44 includes all failures, outputs and original inputs. Next: actual fine-grid geometry/resampling, Region 121 growth and recovery.\n')
    print(json.dumps(dict(passed=True, contract='v94', checks=len(prep['checks']), assets=pres['summary']['asset_count'])))


def delivery():
    old = read(P+'carrand_system_contract_v93.json'); new = read(P+'carrand_system_contract_v94.json')
    for k in old.keys()-{'status', 'supersedes', 'next_work', 'data_retention'}: assert old[k] == new[k], k
    progress = read(new['region121_preparation_progress_v94']['path']); catalogue = read(new['data_retention']['audit']['path'])
    for r in [*catalogue['assets'], *catalogue['original_inputs']]: bound(r)
    live_sources()
    fresh = set(subprocess.check_output(['git', '-c', 'core.quotepath=false', 'ls-files', '--others', '--exclude-standard'], cwd=ROOT, text=True, encoding='utf-8').splitlines())
    files = {T+n for n in TOOLS} | {'ChatGPT/world_model/'+n for n in DOCS}
    files |= {P+'carrand_system_contract_v94.json', E+'carrand_region121_preparation_progress_v1.json', E+'carrand_data_preservation_v44.json'}
    for row in progress['jobs']:
        bound(row['receipt']); rp = row['receipt']['path']; files.add(rp); stem = (ROOT/rp).stem
        for suffix in ('.json', '_dependencies.json'):
            p = P+stem+suffix
            if (ROOT/p).is_file(): files.add(p)
        for path in (ROOT/E/(stem+'.work')).rglob('*'):
            q = path.relative_to(ROOT).as_posix()
            if path.is_file() and q in fresh: files.add(q)
        for snap in read(E+stem+'.work/start.json')['snapshots']:
            q = (ROOT/snap['stored']).relative_to(ROOT).as_posix()
            if q in fresh: files.add(q)
    for q in fresh:
        if q.startswith(E+'carrand_region143_growth_chain_v1/') and q.endswith('.json'):
            name = q.rsplit('/', 1)[-1]
            if name.startswith(('HOLD_', 'ACK_')) or (name.startswith('STEP_') and int(name.split('_')[1]) <= 41): files.add(q)
    dest = E+'carrand_region121_preparation_delivery_v1.json'; files.add(dest); count = 0
    for p in sorted(files-{dest}):
        path = ROOT/p; assert path.is_file() and path.suffix.lower() not in ('.npz', '.npy', '.bin', '.png', '.jpg'), p
        if path.suffix == '.py': ast.parse(path.read_text(encoding='utf-8-sig'), filename=p); count += 1
        if path.suffix == '.json':
            try:
                read(p)
            except Exception as error:
                raise ValueError('Delivery JSON validation failed: '+p) from error
    save(dest, dict(passed=True, contract=ref(P+'carrand_system_contract_v94.json'), progress=new['region121_preparation_progress_v94'],
        assets_reverified=catalogue['summary']['asset_count'], python_sources_parsed=count, files_to_stage=sorted(files),
        scope='Stable Region 121 full native preparation and regional steps 23-41. Active mutable controller logs excluded.'))
    print(json.dumps(dict(passed=True, files=len(files), python_sources_parsed=count)))


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('stage', choices=['record', 'delivery']); args = p.parse_args()
    record() if args.stage == 'record' else delivery()
