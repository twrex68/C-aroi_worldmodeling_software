"""Bind fine-grid fidelity, actual resumed growth and the serial continuation."""
import argparse
import ast
import copy
from datetime import datetime,timezone
import json
import re
import subprocess
from prepare_carrand_region143_context_v3 import ROOT,read,ref,save,P,E,T
from record_carrand_time_and_context_progress_v1 import job
from launch_carrand_scoped_worker_v5 import bound,validate_policy

TOOLS=('build_carrand_fit_region_fine_start_v2.py','carrand_fit_region_native_source_v2.py',
    'verify_carrand_fit_region_return_rounding_v2.py','verify_carrand_fit_region_fine_grid_v2.py',
    'grow_carrand_fit_region_step_v2.py','grow_carrand_fit_region_segment_v2.py','verify_carrand_fit_region_recovery_v2.py',
    'prepare_carrand_region143_fine_v2.py','prepare_carrand_region143_fine_v3.py','prepare_carrand_region143_growth_v2.py',
    'prepare_carrand_fine_compatibility_v1.py','verify_carrand_fine_compatibility_v1.py',
    'run_carrand_region143_growth_chain_v1.py','launch_carrand_region143_chain_v1.ps1','record_carrand_region143_fine_progress_v1.py')
DOCS=('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md','RUN_CONTROL.md','SARAL_INTEGRATION_AUDIT_2026-10-11.md')


def record():
    stems=['carrand_fit_region_143_'+s+'_v3' for s in ('fine_start','fine_k','fine_d','fine_u','fine_acc','return_rounding','fine_verified')]
    stems+=['carrand_fit_region_143_growth_step_v2','carrand_fit_region_143_recovery_verified_v2','carrand_fit_region_143_segment_002_v2',
        'carrand_fine_helpers_compatibility_v1','carrand_northern_segment_031_v2']
    jobs=[job(s) for s in stems];assert all(j['passed'] for j in jobs)
    docs={s:read(j['control']['path']) for s,j in zip(stems,jobs)}
    fine=docs[stems[6]];first=docs[stems[7]];recovery=docs[stems[8]];second=docs[stems[9]];compat=docs[stems[10]]
    assert second['completed_steps']==2 and second['inherited_total_steps']==600 and second['original_no_floor_delegate_calls']==1
    assert first['original_no_floor_delegate_calls']==1 and not first['diffusion_ledger_reported']
    assert fine['native_floor_cells']==fine['model_floor_cells']==0 and fine['inherited_upland_scale']==1
    pres=read(E+'carrand_data_preservation_v41.json');assert pres['passed'] and pres['summary']['asset_count']==1371
    launch=read(E+'carrand_region143_growth_chain_v1_launch.json');chain=read(E+'carrand_region143_growth_chain_v1/START.json')
    assert chain['controller_pid']==launch['controller_pid'] and chain['first_step']==3 and chain['last_step']==600
    assert not (ROOT/E/'carrand_region143_growth_chain_v1/STOPPED.json').exists()
    for r in chain['sources']:bound(r)
    finding=dict(schema='carrand-region143-fine-progress-v1',written_utc=datetime.now(timezone.utc).isoformat(),
        previous_goal_turn_classification='progress: closed nonlocal donors, verified actual native preparation and geometry, preserved v90 and resumed northern growth.',jobs=jobs,
        fine_grid=dict(control=jobs[6]['control'],checks=len(fine['checks']),model_shape=fine['model_shape'],model_cells=fine['model_cells'],model_owned_cells=fine['model_owned_cells'],
            exact_original_driver_replay=True,post_saddle_ownership_preserved=True,native_floor_cells=0,model_floor_cells=0,inherited_steps=600,inherited_upland_scale=1),
        original_floor_branch=dict(empty_support=True,artificial_bounds_added=False,actual_legacy_delegation_verified=True,
            diffusion_volume_diagnostic_reported=False,meaning='No-floor engine path remains the original v7 delegate. Its erosion/deposition/export ledger is verified; absent active-floor diffusion residuals are not fabricated or claimed measured.'),
        actual_growth=dict(first=jobs[7],recovery=jobs[8],second=jobs[9],completed_steps=2,remaining_steps=598,
            exact_float64_resume_and_history=True,protected_model_cells_unchanged=True,sediment_ledger_balanced=True,
            recovery_checks=len(recovery['checks']),second_step_checks=len(second['checks']),raw_growth_complete=False),
        active_floor_compatibility=dict(control=jobs[10]['control'],checks=len(compat['checks']),native_floor_cells=compat['native_floor_cells'],model_floor_cells=compat['model_floor_cells'],
            all_region12_array_bytes_and_geometry_exact=True,existing_region12_growth_inputs_changed=False),
        setup_failure=dict(stopped=ref(E+'carrand_fit_region_143_fine_chain_v2/STOPPED.json'),retained_dependencies=ref(P+'carrand_fit_region_143_fine_start_v2_dependencies.json'),
            numerical_job_launched=False,cause='Inherited geometry prerequisite was appended a second time; the policy validator refused duplicate stage names.',
            correction='Fresh v3 builder uses unique, actual Region 143 source/preparation/geometry receipts and writes setup-stop evidence automatically.'),
        controller=dict(launch=ref(E+'carrand_region143_growth_chain_v1_launch.json'),start=ref(E+'carrand_region143_growth_chain_v1/START.json'),
            pid=launch['controller_pid'],start_utc=launch['controller_start_utc'],parent_pid=28784,parent_hold=chain['northern_hold'],
            first_step=3,last_step=600,initially_waits_for_RUN_RELEASE=True,serial=True,automatic_retry=False,
            on_success='Release northern controller 28784 for step 32.',on_failure='Stop and retain both the failure and the northern hold; do not automatically retry.',
            cooperative_boundary_holds=True),
        preservation=dict(catalogue=ref(E+'carrand_data_preservation_v41.json'),**pres['summary'],stable_northern_step=31,stable_region12_steps=2,stable_region143_steps=2,independent_backup_verified=False),
        no_new_native_fault=True,terrain_complete=False,whole_fits_complete=False,hydrology_complete=False)
    dest=E+'carrand_region143_fine_progress_v1.json';save(dest,finding)
    oldpath=P+'carrand_system_contract_v90.json';old=read(oldpath);c=copy.deepcopy(old)
    c.update(supersedes=ref(oldpath),region143_fine_progress_v91=ref(dest),status='Region 143 fine grid and original schedule verified; two actual erosion steps and exact fresh-process recovery passed. Empty-floor behavior preserves original engine delegation. New serial regional controller will complete steps 3-600, then release northern step 32. Catalogue v41 retains all arrays. Full growth, whole fits, final terrain, review and hydrology remain.')
    c['data_retention']['previous_audit']=old['data_retention']['audit'];c['data_retention']['audit']=finding['preservation']['catalogue']
    c['next_work'][0]=('After the stable delivery, release Region 143 controller %d (%s) through its RUN_RELEASE record. It runs steps 3-600 serially under policy v4 and on success releases the exact northern hold for controller 28784 to resume step 32. Do not release the northern hold independently while this regional chain is active. Use the regional chain HOLD/ACK/RELEASE boundary protocol for intervening numerical work, keeping the northern controller held. Source/configuration pins and stop-on-failure remain. Region 12 remains step 2/300; Region 121 and other complete fitting dependencies remain.')%(launch['controller_pid'],launch['controller_start_utc'])
    c['next_work'][-1]='Catalogue v41 verifies 1371 assets / 7161709845 bytes through northern step 31, Region 12 step 2 and Region 143 step 2 with fine-input and recovery proofs. Later active outputs require a fresh catalogue. Preserve every attempt, source and array. No independent backup or native-fault root cause is claimed; stop and preserve on another native fault.'
    save(P+'carrand_system_contract_v91.json',c)
    status=('**Current Saral integration:** [Contract v91](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v91.json>) '
        'binds the verified 4,972,220-cell Region 143 fine grid, original 600-step schedule, two actual erosion steps and exact fresh-process recovery. '
        'The original no-floor engine path is retained; Region 12 active-floor arrays remain bit-exact under the updated helpers. '
        'Regional controller %d continues steps 3-600 after delivery, then resumes the held northern controller at step 32. '
        'Catalogue v41 preserves 1,371 assets. Remaining growth, whole fits, final terrain, review and hydrology remain.')%launch['controller_pid']
    for name in DOCS[:4]:
        path=ROOT/'ChatGPT/world_model'/name
        with path.open('r',encoding='utf-8',newline='') as f:text=f.read()
        text,n=re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',status,text);assert n==1
        text=re.sub(r'\[integrity catalogue v\d+\]\(<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_data_preservation_v\d+\.json>\)',
            '[integrity catalogue v41](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_data_preservation_v41.json>)',text)
        if name=='HANDOFF_CARRAND_PILOT.md':
            runtime=('**Runtime follow-up:** Contract v91 / SI-228-231. Active work is controlled by Region 143 PID %d, start %s, in carrand_region143_growth_chain_v1. '
                'START is initially held until RUN_RELEASE binds it; inspect the live process and newest result. It runs 3-600, then writes the exact northern RELEASE. '
                'Northern PID 28784 remains alive and held after step 31 by HOLD_carrand_region143_fine_v1.json. Do not release that hold while the regional chain is active. '
                'For other numerical jobs, hold/acknowledge the regional controller at a boundary as well, then resume it through an exact hash-bound RELEASE. '
                'Both controllers stop rather than retry on failure; do not restart from stale observations. Policy v4 remains 1800 seconds / four cores / 12 decimal GB / 256 MiB per serial job. '
                'Region 143 has no native floor constraints and uses its original no-floor branch; 600 steps, scale 1. Region 12 remains at 2/300; northern at 31/300. '
                'Catalogue v41 covers the stable milestone through regional step 2. Further source/fitting dependencies and all final terrain stages remain.')%(launch['controller_pid'],launch['controller_start_utc'])
            text,n=re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',runtime,text);assert n==1
        with path.open('w',encoding='utf-8',newline='') as f:f.write(text)
    audit=f'''

## SI-228: exact fine grid with post-saddle ownership and empty bounds

Fine helpers v2 use the verified preparation's post-saddle owned mask, preserving released passes and excluded crests/spurs. An empty native floor set produces empty sparse constraints and null minima; no artificial floor is inserted. The original driver's resampling statements and argument expressions reproduce all saved starts, ownership, outlets, five geometry arrays and four parameters exactly. All {len(fine['checks'])} checks pass on 4,972,220 model cells, including 2,246,742 owned cells. The original mixed-tile schedule remains 600 steps with coefficient scale 1.

The first profile setup copied an existing geometry prerequisite and appended another. The strict unique-stage check refused it before a profile or numerical worker was created. The dependency manifest and stopped v2 chain are preserved. Fresh builder v3 uses unique actual regional prerequisites and records future setup failures. Its seven bounded jobs all passed.

## SI-229: actual erosion and exact continuation

First step: {jobs[7]['seconds']:.6f} seconds, {jobs[7]['peak_memory_bytes']:,} bytes peak job memory. Second step: {jobs[9]['seconds']:.6f} seconds, {jobs[9]['peak_memory_bytes']:,} bytes. The full model advances through the original no-floor v7 delegate; the actual delegation is observed once per step. Eroded sediment equals deposition plus export/trapping under the inherited ledger check; every protected model cell stays exact. Active-floor diffusion residuals are absent on this inherited branch, and are explicitly unreported rather than fabricated or claimed proven.

The fresh-process recovery proof passes {len(recovery['checks'])} checks at the actual next-engine-call boundary, including every float64 state cell, geometry, parameter, uplift, outlet, ownership, floor and original step duration. It does not itself advance erosion. The second real step passes {len(second['checks'])} checks, receives the exact parent float64 state, and retains prior crest history, ledgers and initial pit baseline. All previous journals remain immutable. Two of 600 regional raw steps are complete; this is not a whole fit or final terrain.

## SI-230: active-floor compatibility and preservation

The new fine-start and rounded-return helpers replay the complete existing Region 12 case. All {len(compat['checks'])} checks pass: every saved field, dtype and geometry fingerprint remains exact, including 27 native and 200 model floor constraints. Region 12's existing growth inputs and checkpoints are unchanged.

Catalogue v41 verifies 1,371 assets / 7,161,709,845 bytes, including all 1,358 prior assets. It contains 1,123 array containers, 182 checkpoint blobs and 66 images. The failed setup, successful numerical receipts, source/configuration snapshots, current arrays and two regional checkpoints are preserved. No new native fault occurred. Prior goal turn was concrete progress; this turn advances actual fine-grid growth and recovery.

## SI-231: serial regional completion followed by northern continuation

Regional controller {launch['controller_pid']} (start {launch['controller_start_utc']}) is launched hidden and initially waits for a hash-bound RUN_RELEASE after this stable delivery. It starts from exact regional step 2 and runs fresh bounded steps 3-600, preserving every checkpoint and stopping on the first failure. Its sources and inputs are pinned; each step verifies its parent, the live northern process creation identity, the exact unreleased northern hold, and enough disk for all remaining maximum-budget outputs. No concurrent numerical job or automatic retry is enabled.

The northern controller 28784 remains alive, cooperatively held after step 31. Only after verified Region 143 step 600 does the regional controller release that exact northern hold so northern step 32 continues. On failure it retains the hold and STOPPED evidence. To perform intervening numerical work, use the same HOLD/ACK/RELEASE protocol against the regional controller, leaving the northern hold intact. Completing this raw regional run still leaves other dependencies, whole fits, final terrain, review and hydrology. Do not mark the terrain complete on the chain's raw-growth COMPLETE record.
'''
    with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('a',encoding='utf-8',newline='') as f:f.write(audit)
    with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('a',encoding='utf-8',newline='') as f:f.write('\n\n## 12 October: serial Region 143 continuation before northern resume\n\nContract v91 / SI-228-231. Region 143 has two actual verified steps on its 4,972,220-cell grid and exact recovery. The new regional controller starts held for delivery, then runs 3-600 under unchanged policy v4. Northern controller 28784 stays held after step 31 until the regional chain completes successfully. Never independently release the northern hold during regional work. Both chains preserve all checkpoints, stop on failure and support cooperative between-step holds. Catalogue v41 verifies the stable 1,371 assets; later active output is excluded until catalogued.\n')
    print(json.dumps(dict(passed=True,contract='v91',jobs=len(jobs),assets=1371,controller=launch['controller_pid'])))


def delivery():
    old=read(P+'carrand_system_contract_v90.json');new=read(P+'carrand_system_contract_v91.json')
    changes={'status','supersedes','data_retention','next_work'}
    for k in old.keys()-changes:assert old[k]==new[k],k
    finding=read(bound(new['region143_fine_progress_v91']).relative_to(ROOT).as_posix())
    pres=read(bound(new['data_retention']['audit']).relative_to(ROOT).as_posix());assert pres['passed']
    for r in [*pres['assets'],*pres['original_inputs']]:bound(r)
    for r in read(E+'carrand_region143_growth_chain_v1/START.json')['sources']:bound(r)
    validate_policy(read(P+'carrand_fit_region_143_segment_002_v2.json'))
    fresh=set(subprocess.check_output(['git','-c','core.quotepath=false','ls-files','--others','--exclude-standard'],cwd=ROOT,text=True,encoding='utf-8').splitlines())
    files={T+n for n in TOOLS}|{'ChatGPT/world_model/'+n for n in DOCS}
    files|={P+'carrand_system_contract_v91.json',P+'carrand_fit_region_143_fine_start_v2_dependencies.json',E+'carrand_data_preservation_v41.json',E+'carrand_region143_fine_progress_v1.json',E+'carrand_region143_growth_chain_v1_launch.json',E+'carrand_region143_growth_chain_v1/START.json'}
    for row in finding['jobs']:
        rp=row['receipt']['path'];bound(row['receipt']);r=read(rp);assert r['accounting']['active_processes']==0 and not r['changed']
        files.add(rp);stem=(ROOT/rp).stem
        files.update(P+stem+s for s in ('.json','_dependencies.json'))
        for path in (ROOT/E/(stem+'.work')).rglob('*'):
            q=path.relative_to(ROOT).as_posix()
            if path.is_file() and q in fresh:files.add(q)
        for snap in read(E+stem+'.work/start.json')['snapshots']:
            q=(ROOT/snap['stored']).relative_to(ROOT).as_posix()
            if q in fresh:files.add(q)
    for q in fresh:
        if q.startswith((E+'carrand_fit_region_143_fine_chain_v2/',E+'carrand_fit_region_143_fine_chain_v3/')):files.add(q)
        if q.startswith(E+'carrand_northern_growth_chain_v2/') and q.endswith('.json'):
            n=q.rsplit('/',1)[-1]
            if n.startswith(('HOLD_','ACK_')) or (n.startswith('STEP_') and int(n.split('_')[1])<=31):files.add(q)
    dest=E+'carrand_region143_fine_delivery_v1.json';files.add(dest);parsed=0
    for p in sorted(files-{dest}):
        path=ROOT/p;assert path.is_file() and path.suffix.lower() not in ('.npy','.npz','.bin','.png','.jpg'),p
        if path.suffix=='.py':ast.parse(path.read_text(encoding='utf-8-sig'),filename=p);parsed+=1
        if path.suffix=='.json':read(p)
    save(dest,dict(passed=True,written_utc=datetime.now(timezone.utc).isoformat(),contract=ref(P+'carrand_system_contract_v91.json'),progress=new['region143_fine_progress_v91'],
        assets_reverified=pres['summary']['asset_count'],historical_contract_fields_unchanged=len(old.keys()-changes),python_files_parsed=parsed,
        regional_controller_sources_unchanged=True,stable_region143_step=2,stable_northern_step=31,files_to_stage=sorted(files),
        scope='Verified stable fine inputs, actual steps/recovery, backward compatibility, launch identity and audit. Future active controller logs and outputs excluded.'))
    print(json.dumps(dict(passed=True,files=len(files),python_files_parsed=parsed,assets=1371)))


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['record','delivery']);args=ap.parse_args()
    record() if args.stage=='record' else delivery()
