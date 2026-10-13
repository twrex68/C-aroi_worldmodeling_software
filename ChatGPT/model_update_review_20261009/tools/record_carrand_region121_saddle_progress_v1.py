"""Record the complete Region 121 held-pass proof and bounded continuation."""
import argparse
import ast
import copy
from datetime import datetime, timezone
import json
import re
import subprocess
from prepare_carrand_region143_context_v3 import ROOT, P, E, T, read, ref, save
from record_carrand_time_and_context_progress_v1 import job
from launch_carrand_scoped_worker_v5 import bound

DOCS = ('README.md', 'HANDOFF_CARRAND_PILOT.md', 'CARRAND_INPUT_CONTRACT.md',
        'CARRAND_RELIEF_METHOD.md', 'RUN_CONTROL.md', 'SARAL_INTEGRATION_AUDIT_2026-10-11.md')
TOOLS = ('prepare_carrand_region121_saddles_v1.py', 'prepare_carrand_region121_saddles_v2.py',
         'prepare_carrand_region121_saddles_v3.py', 'build_carrand_held_noise_v2.py',
         'extend_carrand_region121_source_v1.py', 'inspect_carrand_region121_land_controls_v2.py',
         'build_carrand_held_saddles_v2.py', 'verify_carrand_held_saddles_v2.py',
         'verify_carrand_region121_extended_source_v1.py', 'record_carrand_region121_saddle_progress_v1.py')
STEMS = ['carrand_fit_region_121_saddle_geometry_v1', 'carrand_region121_source_extension_part_v1',
         'carrand_region121_land_controls_v2', 'carrand_region121_source_extension_part_v2',
         'carrand_region121_source_extended_v1', 'carrand_fit_region_121_saddle_geometry_v2']
STEMS += ['carrand_fit_region_121_saddle_noise_'+n+'_v2' for n in ('start12', 'start6', 'start3', 'rim6')]
STEMS += ['carrand_fit_region_121_saddle_donors_v2', 'carrand_fit_region_121_saddles_applied_v3',
          'carrand_fit_region_121_saddles_verified_v3', 'carrand_fit_region_121_preparation_support_v3',
          'carrand_region121_source_extended_verified_v1']
STEMS += ['carrand_fit_region_143_segment_%03d_v2' % i for i in range(14, 23)]


def live_sources():
    for chain in ('carrand_region143_growth_chain_v1', 'carrand_northern_growth_chain_v2'):
        assert not (ROOT/E/chain/'STOPPED.json').exists()
        for r in read(E+chain+'/START.json')['sources']:
            bound(r)


def record():
    jobs = [job(s) for s in STEMS]
    assert [i for i, j in enumerate(jobs) if not j['passed']] == [0, 1]
    controls = {s: read(j['control']['path']) for s, j in zip(STEMS, jobs) if 'control' in j}
    inventory = controls[STEMS[2]]
    extended = controls[STEMS[4]]
    geometry = controls[STEMS[5]]
    donors = controls[STEMS[10]]
    application = controls[STEMS[11]]
    replay = controls[STEMS[12]]
    support = controls[STEMS[13]]
    verified = controls[STEMS[14]]
    assert extended['complete_source_cells'] == verified['complete_source_cells'] == 3329794
    assert application['counts'] == replay['counts'] and replay['counts']['post_saddle_selected'] == 1051769
    assert verified['corrected_metadata']['shared_prior_source_cells'] == 231450
    assert support['missing_context_cells'] == 705472 and len(support['parts']) == 6
    assert all(verified['checks'].values()) and all(replay['checks'].values())
    pres = read(E+'carrand_data_preservation_v43.json')
    assert pres['passed']
    ack = read(E+'carrand_region143_growth_chain_v1/ACK_carrand_region121_saddles_v1.json')
    assert ack['next_step'] == 23 and not ack['worker_active']
    live_sources()
    progress = dict(schema='carrand-region121-saddle-progress-v1', written_utc=datetime.now(timezone.utc).isoformat(),
        previous_goal_turn_classification='progress: complete Region 121 source delivered as v92; Region 143 continued to step 22.',
        jobs=jobs,
        source_extension=dict(source=jobs[4]['control'], verification=jobs[14]['control'],
            cells=verified['complete_source_cells'], added_cells=8632, initial_owned_cells=verified['movable_source_cells'],
            inventory=jobs[2]['control'], inventory_measurements=inventory['measurements'],
            independent_checks=len(verified['checks']), corrected_metadata=verified['corrected_metadata'],
            metadata_corrections=verified['metadata_corrections'], source_arrays_changed=False,
            note='The verification companion supersedes four inherited pre-extension summary statistics only. Bind it alongside the immutable source for future stages.'),
        held_passes=dict(geometry=jobs[5]['control'], geometry_checks=len(geometry['checks']),
            noise_controls=[j['control'] for j in jobs[6:10]], donors=jobs[10]['control'], donor_checks=len(donors['checks']),
            application=jobs[11]['control'], independent_replay=jobs[12]['control'],
            application_checks=len(application['checks']), replay_checks=len(replay['checks']), counts=replay['counts'],
            fixed_height_rounding_max_m=replay['fixed_height_rounding_max_m'],
            source_targets_unchanged=True, original_saddle_arithmetic_unchanged=True,
            unrelated_context_pass_released_cells_excluded=772),
        next_preparation=dict(control=jobs[13]['control'], checks=len(support['checks']),
            native_bbox=support['native_bbox'], proposed_context_bbox=support['proposed_context_bbox'],
            missing_context_cells=support['missing_context_cells'], parts=len(support['parts']),
            required='Extend approved native land priority to all additional context contacts; do not reuse a finite old inventory outside its extent. Then prove original nonlocal operands, native/fine driver geometry and growth.'),
        preservation=dict(catalogue=ref(E+'carrand_data_preservation_v43.json'), **pres['summary'],
            stable_region143_step=22, stable_northern_step=31, stable_region12_step=2, independent_backup_verified=False),
        continuation=dict(controller_pid=4500, creation_filetime=134363345526766463, next_step=23,
            hold=ack['hold'], release_only_after_stable_delivery=True, northern_controller_remains_held=True),
        planning_estimate=dict(remaining_work_percent=[50, 60], remaining_known_erosion_hours=[23, 30],
            provisional_elapsed_days_of_continued_work=[4, 10], excludes='Review pauses and whole-world rollout.',
            scope='Complete Carrand pilot including terrain integration, hydrology and representative other-plate reuse proof.',
            qualification='Planning judgment, not measured overall completion. Region 121 and downstream integration/hydrology remain unbenchmarked.'),
        no_new_native_fault=True, new_geography_approval=False, terrain_complete=False, hydrology_complete=False)
    dest = E+'carrand_region121_saddle_progress_v1.json'
    save(dest, progress)
    oldpath = P+'carrand_system_contract_v92.json'
    old = read(oldpath)
    new = copy.deepcopy(old)
    new.update(supersedes=ref(oldpath), region121_saddle_progress_v93=ref(dest),
        status='Region 121 complete source extended for all six contextual held passes; original saddle effects and selected ownership independently verified. Region 143 preserved through 22/600 and resumes at 23 after delivery. Six outer-context parts, full Region 121 preparation/growth, remaining growth/fits, final terrain and hydrology remain.')
    new['data_retention']['previous_audit'] = old['data_retention']['audit']
    new['data_retention']['audit'] = progress['preservation']['catalogue']
    new['next_work'][0] = ('Release only HOLD_carrand_region121_saddles_v1 after delivery, so existing controller 4500 resumes step 23. '
        'Northern controller 28784 remains held at 31 until Region 143 completes 600 raw steps. Region 12 remains 2/300. '
        'Region 121: bind source extension plus independent corrected-metadata companion, verified saddle effects and exact 1,051,769-cell connected ownership. '
        'Export six outer-context parts with complete native bank/valley priority, then original nonlocal operands, full driver geometry and growth. '
        'Use cooperative checkpoint-boundary holds for other numerical work; jobs remain serial under policy v4 with no automatic retry.')
    new['next_work'][-1] = ('Catalogue v43 preserves stable arrays and all successful/failed attempts through Region 143 step 22, northern step 31 and Region 12 step 2. '
        'Later outputs require a fresh catalogue. Retain immutable pre-extension source statistics and their explicit correction companion. '
        'All arrays and provenance remain preserved; independent backup and prior native-fault causes remain unverified.')
    save(P+'carrand_system_contract_v93.json', new)
    status = ('**Current Saral integration:** [Contract v93](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v93.json>) '
        'binds the enlarged 3,329,794-cell Region 121 source and all six contextual held passes. Original saddle arithmetic and independent replay pass; '
        '1,051,769 cells belong to its connected erosion domain, with 772 unrelated context-pass cells excluded. All 17,924 bank and 1,062 valley targets remain preserved. '
        'Region 143 is preserved through 22/600 and resumes at 23 after delivery; northern stays 31/300 and Region 12 stays 2/300. '
        'Catalogue v43 preserves all attempts. Outer-context completion, full preparation/growth/fits, terrain integration, review and hydrology remain.')
    for name in DOCS[:4]:
        path = ROOT/'ChatGPT/world_model'/name
        with path.open(encoding='utf-8', newline='') as f:
            text = f.read()
        text, count = re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*', status, text)
        assert count == 1
        text = re.sub(r'\[integrity catalogue v\d+\]\(<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_data_preservation_v\d+\.json>\)',
            '[integrity catalogue v43](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_data_preservation_v43.json>)', text)
        if name == 'HANDOFF_CARRAND_PILOT.md':
            runtime = ('**Runtime follow-up:** Contract v93 / SI-236-240. Regional controller 4500 (creation FILETIME 134363345526766463) is held at step 22 for delivery. '
                'Release only HOLD_carrand_region121_saddles_v1 after delivery to resume 23. Northern controller 28784 remains held at 31; the regional controller releases it only after 600. '
                'Inspect actual process identities, release records and newest receipts before acting. Region 121 saddle effects are verified, but six outer-context parts and original nonlocal preparation/geometry/growth remain. '
                'Use the independent extended-source verification companion for four corrected metadata totals; no source or saddle arrays changed. '
                'Region 12 stays 2/300. Policy v4 remains 1800 seconds / four cores / 12 decimal GB / 256 MiB per serial job; no automatic retry. Catalogue v43 covers regional step 22.')
            text, count = re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*', runtime, text)
            assert count == 1
        with path.open('w', encoding='utf-8', newline='') as f:
            f.write(text)
    audit = f'''

## SI-236: sixth contextual pass requires a complete source enclosure

The previous goal turn made concrete progress: v92 preserved complete native land priority and resumed regional growth. Region 143 has now reached 22/600. Both existing controllers are cooperatively held; no numerical worker was interrupted. The first Region 121 saddle-geometry job correctly failed an ordinary assertion: the five passes touching original ownership omitted context pass 20. Its padded effect extended beyond the old right edge. All six passes (1, 15, 16, 17, 18, 20) must be calculated from complete context, even when one does not belong to the selected growth region.

## SI-237: expanded native land controls and exact source extension

The first four-column source extension failed the bank-mask guard: the finite old inventory did not cover 120 additional bank cells and seven water cells. No guard was bypassed. The corrected full-context inventory passes {len(inventory['checks'])} checks, including all previous controls unchanged. The 3,329,794-cell buffer carries 17,924 bank cells, all 1,062 valley cells, 54,303 wet cells and 6,926 fixed inner banks. The 145 analytic mean flags remain covered by the already reconciled native pack. The extra 8,632 cells are context only; initial source ownership stays 1,048,830.

All prior source values and dtypes survive the extension exactly. Independent verification passes {len(verified['checks'])} checks, including all twenty fields across the entire enlarged 231,450-cell northern overlap, resampled physical contacts, native targets and fixed routing. It found four inherited summary totals in the immutable extension record: source-domain cells 1,361,565 -> 1,366,317; unrelated source cells 312,735 -> 317,487; shared prior source cells 230,850 -> 231,450; source-tile bytes 84,528,033 -> 84,754,107. The verified companion explicitly supersedes those totals. Payloads and downstream saddle results are unchanged and remain valid; never silently rewrite the original record.

## SI-238: original held-pass arithmetic, noise and donors proven

All six held-pass geometries pass {len(geometry['checks'])} checks against original global identities and a second complete enclosure. Four original full-sheet-normalized noise fields are retained with their original working precision. Donors pass {len(donors['checks'])} independent checks, including exact alternate-context ties and strictly farther omitted support. The original D47 saddle block is applied unedited; all original masks, relief and coefficients are retained.

The original block casts working start heights to float32. The corrected verifier tests that exact representation and separately retains authoritative float64 targets, instead of demanding impossible float64 equality after the original cast. Largest fixed-height rounding is {replay['fixed_height_rounding_max_m']:.12g} m (about 0.061 mm), with no change beyond the original float32 rounding. All fixed water/bank controls and shore minima pass.

## SI-239: select only the connected Region 121 domain

The context includes a sixth pass associated with a different region. Seeding all released pass cells would incorrectly add that unrelated component. Selection now seeds surviving original Region 121 members, using the unchanged original post-saddle domain; all context pass effects remain saved. Of 3,956 released cells, 3,184 join Region 121 and 772 remain unrelated context. Removing 245 held cells leaves exactly 1,051,769 selected cells in one connected component. Application passes {len(application['checks'])} checks; independent replay passes {len(replay['checks'])}, including alternative enclosure, original equations, independent disk connectivity and fixed routing. Region 121 erosion has not yet begun.

The preparation-support inventory passes {len(support['checks'])} checks. Six outer-context parts must add 705,472 cells around the preserved source; their proposed box is [1488, 3830, 1247, 2970]. Extend native bank/valley priority to any new contacts rather than applying the finite inventory outside its bounds. Full-context nonlocal operands, native/fine geometry and growth remain next.

## SI-240: preservation, continuation and provisional completion estimate

Catalogue v43 preserves {pres['summary']['asset_count']:,} assets / {pres['summary']['bytes']:,} bytes and verifies all previous v42 assets unchanged. Both ordinary failed attempts, corrected exports, inventories, noise/donor fields, saddle payload/replay and regional steps 14-22 retain their source/configuration snapshots and receipts. No new native fault occurred. Release only the exact regional saddle hold after stable delivery; keep northern held until regional growth completes. All jobs remain serial with the approved 1800-second limit, four-core affinity, 12 decimal GB memory and 256 MiB output.

At the author's status request, the planning estimate remains 50-60% of the full Carrand pilot work left, including hydrology and representative reuse proof. Three already measured growth sequences alone need roughly 23-30 further serial hours. Region 121 and downstream fitting/integration/hydrology are not yet fully timed. Provisionally allow 4-10 days of continued work plus review pauses; this excludes whole-world rollout and is not a measured overall completion percentage. Final stages still include full terrain fitting/carving/joins, independent terrain and checkpoint proof, author visual review, estuary/tailwater, current catchments/forcing, separate lake/system ledgers and other-plate checks.
'''
    with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('a', encoding='utf-8', newline='') as f:
        f.write(audit)
    with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('a', encoding='utf-8', newline='') as f:
        f.write('\n\n## 12 October: Region 121 contextual held passes verified\n\nContract v93 / SI-236-240: all six contextual held passes and independent replay pass; selected erosion ownership is 1,051,769 cells. Expanded source metadata has an explicit independent correction companion. Region 143 is held at 22/600 for delivery; release only carrand_region121_saddles_v1 to resume 23. Northern stays 31/300 and Region 12 stays 2/300. Catalogue v43 preserves both failed attempts and all corrected arrays. Six outer-context parts and full Region 121 driver preparation remain. No geography question or policy change.\n')
    print(json.dumps(dict(passed=True, contract='v93', assets=pres['summary']['asset_count'])))


def delivery():
    old = read(P+'carrand_system_contract_v92.json')
    new = read(P+'carrand_system_contract_v93.json')
    for k in old.keys()-{'status', 'supersedes', 'next_work', 'data_retention'}:
        assert old[k] == new[k], k
    progress = read(new['region121_saddle_progress_v93']['path'])
    catalogue = read(new['data_retention']['audit']['path'])
    for r in [*catalogue['assets'], *catalogue['original_inputs']]:
        bound(r)
    live_sources()
    fresh = set(subprocess.check_output(['git', '-c', 'core.quotepath=false', 'ls-files', '--others', '--exclude-standard'],
        cwd=ROOT, text=True, encoding='utf-8').splitlines())
    files = {T+n for n in TOOLS} | {'ChatGPT/world_model/'+n for n in DOCS}
    files |= {P+'carrand_system_contract_v93.json', P+'carrand_region121_source_extension_plan_v1.json',
              E+'carrand_region121_saddle_progress_v1.json', E+'carrand_data_preservation_v43.json'}
    for row in progress['jobs']:
        bound(row['receipt'])
        rp = row['receipt']['path']
        files.add(rp)
        stem = (ROOT/rp).stem
        for suffix in ('.json', '_dependencies.json'):
            p = P+stem+suffix
            if (ROOT/p).is_file():
                files.add(p)
        for path in (ROOT/E/(stem+'.work')).rglob('*'):
            q = path.relative_to(ROOT).as_posix()
            if path.is_file() and q in fresh:
                files.add(q)
        for snap in read(E+stem+'.work/start.json')['snapshots']:
            q = (ROOT/snap['stored']).relative_to(ROOT).as_posix()
            if q in fresh:
                files.add(q)
    for q in fresh:
        if q.startswith(E+'carrand_region143_growth_chain_v1/') and q.endswith('.json'):
            name = q.rsplit('/', 1)[-1]
            if name.startswith(('HOLD_', 'ACK_')) or (name.startswith('STEP_') and int(name.split('_')[1]) <= 22):
                files.add(q)
    dest = E+'carrand_region121_saddle_delivery_v1.json'
    files.add(dest)
    count = 0
    for p in sorted(files-{dest}):
        path = ROOT/p
        assert path.is_file() and path.suffix.lower() not in ('.npz', '.npy', '.bin', '.png', '.jpg'), p
        if path.suffix == '.py':
            ast.parse(path.read_text(encoding='utf-8-sig'), filename=p)
            count += 1
        if path.suffix == '.json':
            read(p)
    save(dest, dict(passed=True, contract=ref(P+'carrand_system_contract_v93.json'),
        progress=new['region121_saddle_progress_v93'], assets_reverified=catalogue['summary']['asset_count'],
        python_sources_parsed=count, files_to_stage=sorted(files),
        scope='Stable Region 121 saddle milestone and regional steps 14-22. Active mutable logs excluded.'))
    print(json.dumps(dict(passed=True, files=len(files), python_sources_parsed=count)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=['record', 'delivery'])
    args = parser.parse_args()
    record() if args.stage == 'record' else delivery()
