"""Preserve actual native preparation and measured working-grid geometry."""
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
from launch_carrand_scoped_worker_v5 import bound

CHAIN = E+'carrand_region121_growth_chain_v1/'
TOOLS = ('build_carrand_fit_region_preparation_v4.py', 'carrand_fit_region_native_preparation_v4.py',
    'carrand_small_preparation_context_v1.py', 'measure_carrand_fit_region_geometry_v2.py',
    'measure_carrand_remaining_geometry_v1.py', 'prepare_carrand_remaining_geometry_v1.py',
    'prepare_carrand_remaining_preparation_v1.py', 'prepare_carrand_remaining_preparation_v2.py',
    'repair_carrand_remaining_preparation_profile_v1.py', 'run_carrand_remaining_preparation_v1.py',
    'run_carrand_remaining_preparation_v2.py', 'verify_carrand_fit_region_preparation_v4.py',
    'audit_carrand_preservation_v27.ps1', 'record_carrand_remaining_preparation_progress_v1.py', 'record_carrand_remaining_preparation_progress_v2.py', 'record_carrand_remaining_preparation_progress_v3.py')
STEMS = ['carrand_remaining_preparation_part_1_v1', 'carrand_remaining_preparation_part_1_v2',
    'carrand_remaining_preparation_part_2_v2', 'carrand_remaining_preparation_verified_v2',
    'carrand_remaining_geometry_v1']
STEMS += ['carrand_fit_region_121_segment_%03d_v1' % i for i in range(42,75)]


def record():
    jobs = [job(s) for s in STEMS]
    assert [s for s,r in zip(STEMS,jobs) if not r['passed']] == [STEMS[0]]
    by_name = dict(zip(STEMS,jobs))
    prep = read(by_name['carrand_remaining_preparation_verified_v2']['control']['path'])
    geom = read(by_name['carrand_remaining_geometry_v1']['control']['path'])
    assert prep['passed'] and geom['passed'] and all(prep['checks'].values()) and all(geom['checks'].values())
    assert len(prep['regions']) == len(geom['regions']) == 63
    assert all(r['passed'] and r['inherited_tile_steps'] == 300 and r['inherited_upland_scale'] == 2 for r in prep['regions'])
    assert geom['branches'] == {'rows_up':63} and geom['movable_floor_cells'] == 4
    floors = [r['initial_region'] for r in geom['regions'] if r['movable_floor_cells']]
    assert floors == [66]
    ack = read(CHAIN+'ACK_carrand_remaining_preparation_v1.json')
    assert ack['next_step'] == 75 and not ack['worker_active'] and ack['hold'] == ref(CHAIN+'HOLD_carrand_remaining_preparation_v1.json')
    assert not (ROOT/CHAIN/'RELEASE_carrand_remaining_preparation_v1.json').exists()
    check_chains()
    pres = read(E+'carrand_data_preservation_v49.json'); assert pres['passed']
    incident = read(E+'carrand_preservation_parser_incident_v1.json'); assert not incident['report_written']
    progress = dict(schema='carrand-remaining-preparation-progress-v1',written_utc=datetime.now(timezone.utc).isoformat(),jobs=jobs,
        previous_goal_turn_classification='Progress: all63 contexts, noise operands and independent water repairs delivered; Region121 resumed and reached74.',
        preparation=dict(control=by_name['carrand_remaining_preparation_verified_v2']['control'],regions=63,
            checks=prep['regional_checks'],native_cells=sum(r['native_shape'][0]*r['native_shape'][1] for r in prep['regions']),
            owned_cells=sum(r['owned_cells'] for r in prep['regions']),primary_arrays_replayed_exactly=True,
            source_arrays_unchanged=True,original_global_saddle_working_casts_preserved=True,
            inherited_tile_steps=300,inherited_upland_scale=2,movable_floor_cells=4,floor_regions=floors),
        geometry=dict(control=by_name['carrand_remaining_geometry_v1']['control'],checks=geom['regional_checks'],
            branches=geom['branches'],model_cells=geom['model_cells'],original_registered_metrics_byte_verified=True,
            actual_original_branch_planner_used=True,full_resampling_verified=False,terrain_grown=False),
        issues=[dict(issue='Missing held_passes binding in first batch profile',attempt=by_name[STEMS[0]]['receipt'],
                    correction='Fresh v2 batch profile/wrapper copy the actual held-pass control to the batch and each region. Native numerical modules unchanged.'),
                dict(issue='Four movable native shore-floor constraints occur in Region66',
                    correction='Retain explicitly in working-grid resampling and erosion; do not generalize no-floor treatment from other regions.',resolved=False),
                dict(issue='Managed PowerShell JSON synchronization exception during audit',record=ref(E+'carrand_preservation_parser_incident_v1.json'),
                    correction='Version27 dictionary JSON reader/traversal; unchanged hashing and binding gates. Passing catalogue does not establish runtime root cause.')],
        preservation=dict(catalogue=ref(E+'carrand_data_preservation_v49.json'),**pres['summary'],
            stable_region121_step=74,stable_region143_step=57,stable_northern_step=31,stable_region12_step=2,independent_backup_verified=False),
        continuation=dict(controller_pid=40604,creation_filetime=134363406031906880,hold=ack['hold'],next_step=75,
            release_only_after_delivery=True,parents_remain_held=True,
            next='Working-grid resampling, floor carry, original parameters and300-step growth for all63 regions. Continue larger growth chains, then51 whole fits and later stages.'),
        estimate=dict(scope='Carrand terrain/hydrology pilot and representative reuse proof; excludes whole-world rollout.',
            remaining_work_percent=[50,60],identifiable_serial_compute_hours=[25,35],continued_work_days=[4,10],
            excludes_author_review_wait=True,confidence='low',method='Broad engineering judgement, not equal-weight stage counts or a fixed delivery promise.'),
        new_author_decision_needed=False,terrain_complete=False,whole_fits_complete=False,hydrology_complete=False)
    dest = E+'carrand_remaining_preparation_progress_v1.json';save(dest,progress)
    old_path = P+'carrand_system_contract_v98.json';old = read(old_path);new = copy.deepcopy(old)
    new.update(supersedes=ref(old_path),remaining_preparation_progress_v99=ref(dest),
        status='All63 native preparations independently verified; original geometry selects63 rows-up working grids,7,724,800 cells. Four movable floor cells in Region66 remain to carry. Working grids, growth and whole fits remain. Region121 resumes75 after delivery; parents held. Cataloguev49 retained.')
    new['data_retention']['previous_audit'] = old['data_retention']['audit']
    new['data_retention']['audit'] = progress['preservation']['catalogue']
    new['next_work'][0] = 'After stable delivery release only HOLD_carrand_remaining_preparation_v1 for Region121 controller40604 to resume75. Child completion600 releases Region143 at58; regional completion600 releases northern at32. Do not release parents manually. All63 native preparations pass; use the exact saved arrays and original rows-up working shapes, preserving four movable native floors in Region66. Complete working-grid preparation, growth and51 whole fitting groups. Region12 remains2/300.'
    new['next_work'][-1] = 'Cataloguev49 preserves all3,185 prior assets and both original inputs unchanged, new native preparation arrays and Region121 checkpoints42–74. Preserve failed first profile, parser incident and all source snapshots. Later live outputs need another catalogue. No independent backup or completed terrain is claimed.'
    save(P+'carrand_system_contract_v99.json',new)
    status = '**Current Saral integration:** [Contract v99](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v99.json>) binds independently verified native preparation for all 63 remaining source regions (3,918 checks) and registered geometry (1,260 checks). All use the original rows-up working branch, totaling 7,724,800 model cells. Four movable shore-floor constraints in Region 66 must survive resampling and erosion. Working-grid arrays, growth and whole fits remain. Region 121 resumes at 75 after delivery; Region 143 remains at 57 and northern at 31. Catalogue v49 preserves the arrays and evidence. Final terrain integration, review and hydrology remain.'
    runtime = '**Runtime follow-up:** Contract v99 / SI-264–268. Controller 40604 (FILETIME 134363406031906880) is held at74/600 by HOLD_carrand_remaining_preparation_v1; release only that exact hold after delivery to resume75. Parent4500 remains57/600 and northern28784 remains31/300. Do not release either parent manually. Check actual process identities, newest receipts and release records. Next use all63 verified native preparations and geometry controls to prepare working grids, retaining Region66 floors; then original growth and whole fits. Keep serial 1,800-second / four-core / 12 decimal GB / 256 MiB policy, one attempt, no automatic retry.'
    for name in DOCS[:4]:
        path = ROOT/'ChatGPT/world_model'/name
        with path.open(encoding='utf-8',newline='') as f:text=f.read()
        text,n = re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',status,text);assert n==1
        text = re.sub(r'\[integrity catalogue v\d+\]\(<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_data_preservation_v\d+\.json>\)',
            '[integrity catalogue v49](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_data_preservation_v49.json>)',text)
        if name=='HANDOFF_CARRAND_PILOT.md':
            text,n = re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',runtime,text);assert n==1
        with path.open('w',encoding='utf-8',newline='') as f:f.write(text)
    audit = f'''

## SI-264: actual native preparation for all 63 remaining regions

The original driver preparation now runs against all63 complete regional contexts and saved whole-sheet noise operands. Ownership remains separate: {progress['preparation']['owned_cells']:,} owned cells across {progress['preparation']['native_cells']:,} native buffered cells. The original globally active saddle branch casts working inputs even where no held pass intersects locally. The new context adapter reproduces those casts and neutral saddle fields only after proving no held-pass bounding box intersects the complete context. Original source arrays remain unchanged.

The first profile omitted the actual held_passes binding and failed with KeyError before numerical preparation. Its receipt and partial profile are retained. Fresh version2 adds that binding to the batch and each child; the numerical modules are unchanged. Part1 and part2 pass. The second part exactly replays all six primary arrays, then saves the original secondary fields and ownership/control masks. A fresh independent verifier passes {prep['regional_checks']:,} checks. Each region retains the inherited300 steps and uplift scale2. This proves native preparation, not working-grid resampling or erosion.

## SI-265: actual registered geometry and four shore constraints

All63 original native geometry fields are independently replayed and byte-checked. The actual original fine-mode planner selects rows-up for every region, totaling {geom['model_cells']:,} working cells. All {geom['regional_checks']:,} geometry checks pass. No working arrays or erosion were generated by this geometry measurement; memory estimates are lower bounds only.

Region66 carries four movable shore-floor cells. The earlier generalization that the remaining regions contain no owned floor constraints must not be used. Resampling, floating-point return and erosion must preserve these four constraints. The other62 regions have none. This is a measured integration obligation, not new geography or permission to change levels.

## SI-266: preservation parser incident and retained repair

Preservation auditv26 failed in PowerShell ConvertFrom-Json with a managed synchronization exception before writing cataloguev49. The exact input at failure was not reported. The incident record preserves that limitation; no native process crash or terrain mutation was observed. New auditorv27 uses dictionary JSON objects and dictionary traversal while preserving every binding, hash, length and missing-file gate. A passing audit does not prove the underlying runtime defect resolved. One read-only rg command also used a literal wildcard Windows path; a filename-filter search corrected that navigation miss without changing data.

Cataloguev49 passes: {pres['summary']['asset_count']:,} assets, {pres['summary']['bytes']:,} bytes, all3,185 prior assets and both original inputs unchanged. It includes native preparation arrays and Region121 checkpoints42–74. Integrity retention is not a verified independent backup. Failed attempts, scripts, controls and snapshots remain preserved.

## SI-267: checkpoint-boundary continuation

Region121 reached74/600 before acknowledging HOLD_carrand_remaining_preparation_v1 for step75; no numerical worker was interrupted. Its exact process identity and both held parents were rechecked. After committed delivery release only this child hold. Successful child completion600 releases Region143 at58; regional completion600 releases northern at32. Source pins remain unchanged; no automatic retry or simultaneous numerical jobs are introduced.

## SI-268: remaining-work estimate and scope

The status estimate remains50–60% work remaining for the Carrand terrain/hydrology pilot and representative reuse proof, not the world rollout. Identifiable serial compute is approximately25–35hours; broader continued implementation and verification approximately4–10days, excluding author review waits. These are low-confidence engineering estimates, not an equal-weight checklist percentage or guaranteed finish date.

Remaining work: working-grid preparation and original erosion for the63 regions and the unfinished larger domains;51 whole fitting groups and native return; source lake-ID migration; actual receiving carve of3,941 features and26 seals; complete glacial/seam/interior/integrity stages and land/island/river joins; review plates; catchments, compatible forcing and separate lake/system ledgers; downstream tailwater/coast and hydraulics; representative reuse proof on other terrain. The goal remains active. No new author decision is needed for this milestone.
'''
    with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('a',encoding='utf-8',newline='') as f:f.write(audit)
    with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('a',encoding='utf-8',newline='') as f:
        f.write('\n\n## 13 October: all smaller-region native preparations verified\n\nContractv99 / SI-264–268. All63 native preparations and registered geometry pass. Working grids and growth remain; Region66 has four movable floor constraints. Preservation audit parser incident retained; dictionary-reader auditv27 passes unchanged integrity gates. Cataloguev49 retains every array and Region121 checkpoint42–74. Release only remaining_preparation_v1 after delivery to resume75; parents remain held.\n')
    print(json.dumps(dict(passed=True,contract='v99',preparation_checks=prep['regional_checks'],geometry_checks=geom['regional_checks'],assets=pres['summary']['asset_count'])))


def delivery():
    old = read(P+'carrand_system_contract_v98.json');new = read(P+'carrand_system_contract_v99.json')
    for k in old.keys()-{'status','supersedes','next_work','data_retention'}:assert old[k]==new[k],k
    progress=read(new['remaining_preparation_progress_v99']['path']);catalogue=read(new['data_retention']['audit']['path'])
    for r in [*catalogue['assets'],*catalogue['original_inputs']]:bound(r)
    check_chains()
    fresh=set(subprocess.check_output(['git','-c','core.quotepath=false','ls-files','--others','--exclude-standard'],cwd=ROOT,text=True,encoding='utf-8').splitlines())
    files={T+n for n in TOOLS}|{'ChatGPT/world_model/'+n for n in DOCS}
    files|={P+'carrand_system_contract_v99.json',E+'carrand_remaining_preparation_progress_v1.json',E+'carrand_data_preservation_v49.json',E+'carrand_preservation_parser_incident_v1.json',E+'carrand_delivery_parser_incident_v1.json',E+'carrand_delivery_parser_incident_v2.json'}
    for row in progress['jobs']:
        bound(row['receipt']);rp=row['receipt']['path'];files.add(rp);stem=(ROOT/rp).stem
        for suffix in ('.json','_dependencies.json'):
            p=P+stem+suffix
            if (ROOT/p).is_file():files.add(p)
        for path in (ROOT/E/(stem+'.work')).rglob('*'):
            q=path.relative_to(ROOT).as_posix()
            if path.is_file() and q in fresh:files.add(q)
        for snap in read(E+stem+'.work/start.json')['snapshots']:
            q=(ROOT/snap['stored']).relative_to(ROOT).as_posix()
            if q in fresh:files.add(q)
    for q in fresh:
        if q.startswith(CHAIN) and q.endswith('.json'):
            name=q.rsplit('/',1)[-1]
            if name.startswith(('HOLD_','ACK_')) or (name.startswith('STEP_') and int(name.split('_')[1])<=74):files.add(q)
    dest=E+'carrand_remaining_preparation_delivery_v3.json';files.add(dest);count=0
    for p in sorted(files-{dest}):
        path=ROOT/p;assert path.is_file() and path.suffix.lower() not in ('.npz','.npy','.bin','.png','.jpg'),p
        if path.suffix=='.py':ast.parse(path.read_text(encoding='utf-8-sig'),filename=p);count+=1
        if path.suffix=='.json':
            before=ref(p)
            raw=path.read_bytes()
            try:
                decoder=json.JSONDecoder()
                decoder.parse_string=json.decoder.py_scanstring
                decoder.scan_once=json.scanner.py_make_scanner(decoder)
                decoder.decode(raw.decode('utf-8-sig'))
                import hashlib
                assert hashlib.sha256(raw).hexdigest()==before['sha256'] and len(raw)==before['bytes'],p
            except (ValueError,UnicodeError) as error:
                raise RuntimeError(json.dumps(dict(path=p,identity=before,error=str(error)))) from error
            assert ref(p)==before,p
    save(dest,dict(passed=True,contract=ref(P+'carrand_system_contract_v99.json'),progress=new['remaining_preparation_progress_v99'],
        assets_reverified=catalogue['summary']['asset_count'],python_sources_parsed=count,files_to_stage=sorted(files),
        scope='All63 native preparations and registered geometry; Region121 checkpoints42–74. Mutable controller logs excluded.'))
    print(json.dumps(dict(passed=True,files=len(files),python_sources_parsed=count)))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['record','delivery'])
    record() if parser.parse_args().stage=='record' else delivery()
