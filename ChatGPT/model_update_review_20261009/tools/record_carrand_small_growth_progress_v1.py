"""Record complete working grids, two full schedules and the serial continuation."""
import argparse
import ast
import copy
from datetime import datetime,timezone
import json
import re
import subprocess
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,save
from record_carrand_time_and_context_progress_v1 import job
from record_carrand_region121_saddle_progress_v1 import DOCS
from record_carrand_region121_growth_progress_v1 import check_chains
from launch_carrand_scoped_worker_v5 import bound

CHAIN=E+'carrand_small_growth_chain_v1/'
PARENT=E+'carrand_region121_growth_chain_v1/'
TOOLS=('prepare_carrand_remaining_fine_v1.py','run_carrand_remaining_fine_v1.py','verify_carrand_fit_region_fine_grid_v5.py',
    'grow_carrand_small_region_full_v1.py','prepare_carrand_small_growth_v1.py','prepare_carrand_small_growth_v2.py',
    'verify_carrand_small_growth_equivalence_v1.py','prepare_carrand_small_growth_equivalence_v1.py',
    'run_carrand_small_growth_chain_v1.py','launch_carrand_small_growth_chain_v1.ps1','record_carrand_small_growth_progress_v1.py')
STEMS=['carrand_remaining_fine_'+s+'_v1' for s in ('start','k','d','u','acc','rounding','verify')]
STEMS+=['carrand_small_region_066_full_c050_v2','carrand_small_region_066_full_c300_v2','carrand_small_growth_equivalence_v1','carrand_small_region_007_full_c050_v2']
STEMS+=['carrand_fit_region_121_segment_%03d_v1'%i for i in range(75,94)]


def chain_checks():
    check_chains()
    start=read(CHAIN+'START.json');assert not (ROOT/CHAIN/'STOPPED.json').exists()
    for r in start['sources']:bound(r)
    ack=read(PARENT+'ACK_carrand_remaining_fine_v1.json')
    assert ack['hold']==ref(PARENT+'HOLD_carrand_remaining_fine_v1.json') and ack['next_step']==94 and not ack['worker_active']
    assert not (ROOT/PARENT/'RELEASE_carrand_remaining_fine_v1.json').exists()
    return start


def record():
    jobs=[job(s) for s in STEMS];assert all(r['passed'] for r in jobs)
    by_name=dict(zip(STEMS,jobs))
    fine=read(by_name['carrand_remaining_fine_verify_v1']['control']['path'])
    rounding=read(by_name['carrand_remaining_fine_rounding_v1']['control']['path'])
    comparison=read(by_name['carrand_small_growth_equivalence_v1']['control']['path'])
    a=read(by_name['carrand_small_region_066_full_c050_v2']['control']['path'])
    b=read(by_name['carrand_small_region_007_full_c050_v2']['control']['path'])
    assert fine['full_resampling_verified'] and len(fine['regions'])==63 and fine['model_cells']==7724800
    assert fine['native_floor_cells']==4 and fine['model_floor_cells']==28
    assert comparison['exact_whole_schedule_equivalence'] and comparison['maximum_float64_difference_m']==0
    assert all(c['raw_growth_complete'] and c['completed_steps']==300 and all(c['checks'].values()) for c in (a,b))
    launch=read(E+'carrand_small_growth_chain_v1_launch.json');start=chain_checks()
    assert len(start['regions'])==61 and launch['controller_pid']==start['controller_pid']
    assert not (ROOT/CHAIN/'RUN_RELEASE.json').exists()
    pres=read(E+'carrand_data_preservation_v50.json');assert pres['passed']
    progress=dict(schema='carrand-small-growth-progress-v1',written_utc=datetime.now(timezone.utc).isoformat(),jobs=jobs,
        previous_goal_turn_classification='Progress: all63 native preparations and geometry delivered asv99; erosion resumed and reached93.',
        working_grids=dict(control=by_name['carrand_remaining_fine_verify_v1']['control'],regions=63,model_cells=fine['model_cells'],
            checks=fine['regional_checks'],native_floor_cells=4,model_floor_cells=28,floor_region=66,
            limiting_native_float32_margin_m=next(r['limiting_native_float32_floor_margin_min_m'] for r in fine['regions'] if r['initial_region']==66),
            rounding_control=by_name['carrand_remaining_fine_rounding_v1']['control'],rounding_checks=rounding['regional_checks'],
            original_AST_inputs_every_cell_exact=True,original_geometry_bytes_exact=True,separate_ownership_retained=True),
        raw_growth=dict(completed_regions=[66,7],completed_steps_each=300,remaining_regions=61,
            floor_region_control=by_name['carrand_small_region_066_full_c050_v2']['control'],largest_region_control=by_name['carrand_small_region_007_full_c050_v2']['control'],
            largest_model_cells=b['model_cells'],largest_diffusion_substeps=b['diffusion_substeps'],
            largest_job_seconds=by_name['carrand_small_region_007_full_c050_v2']['seconds'],
            largest_peak_bytes=by_name['carrand_small_region_007_full_c050_v2']['peak_memory_bytes'],
            checkpoints_per_region=6,checkpoint_steps=50,complete_histories_and_ledgers_retained=True),
        exact_comparison=dict(control=by_name['carrand_small_growth_equivalence_v1']['control'],region=66,checks=len(comparison['checks']),
            compared_full_steps=300,maximum_float64_difference_m=0,crest_history_and_pit_baseline_exact=True,all_numerical_ledger_fields_exact=True,only_elapsed_seconds_excluded=True),
        controller=dict(launch=ref(E+'carrand_small_growth_chain_v1_launch.json'),start=ref(CHAIN+'START.json'),
            pid=launch['controller_pid'],start_utc=launch['controller_start_utc'],regions=start['regions'],serial=True,automatic_retry=False,
            parent_pid=40604,parent_creation_filetime=134363406031906880,parent_held_step=93,parent_resume_step=94,
            initial_RUN_RELEASE_required=True,parent_release_only_after_all63_complete=True),
        preservation=dict(catalogue=ref(E+'carrand_data_preservation_v50.json'),**pres['summary'],stable_region121_step=93,
            stable_region143_step=57,stable_northern_step=31,stable_region12_step=2,independent_backup_verified=False),
        issues=[dict(record=ref(E+'carrand_small_growth_profile_refusal_v1.json'),
                    finding='First whole-schedule profile missed required stage names; validation refused before worker launch.',
                    fix='Version2 binds actual completed native-source, preparation, resampling and checkpoint receipts under their required names. No gate weakened.'),
                dict(finding='Read-only navigation used one nonexistent abbreviated verifier filename.',fix='Actual filename inventory resolved fine_grid_v4. No data changed.')],
        new_author_decision_needed=False,whole_fits_complete=False,terrain_complete=False,hydrology_complete=False)
    dest=E+'carrand_small_growth_progress_v1.json';save(dest,progress)
    old_path=P+'carrand_system_contract_v99.json';old=read(old_path);new=copy.deepcopy(old)
    new.update(supersedes=ref(old_path),small_growth_progress_v100=ref(dest),
        status='All63 original working grids independently verified. Region66 and largest small Region7 completed300-step schedules. Whole-schedule checkpoint comparison on66 is byte-exact. Serial child will finish61 regions before releasing Region121 at94. Cataloguev50 preserves all outputs; whole fits and later terrain/hydrology remain.')
    new['data_retention']['previous_audit']=old['data_retention']['audit'];new['data_retention']['audit']=progress['preservation']['catalogue']
    new['next_work'][0]='After committed delivery release only the new small-growth controller RUN_RELEASE bound to its START. It completes61 remaining regions at300 steps each, with all original working inputs and50-step journals retained, then releases Region121 at94. Region121 then finishes600 and releases Region143 at58; regional completion releases northern32. Do not manually release parents. Use the active child boundary hold before other numerical jobs. Region12 remains2/300. After all raw growth complete, continue51 whole fits and native return.'
    new['next_work'][-1]='Cataloguev50 preserves all3,377 prior assets and both original inputs unchanged, all63 fine arrays, full Region66/7 journals and Region121 steps75–93. Failed profile construction is retained. Later live outputs need a new catalogue. No independent backup or completed terrain is claimed.'
    save(P+'carrand_system_contract_v100.json',new)
    status='**Current Saral integration:** [Contract v100](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v100.json>) binds all 63 verified working grids and original parameters. Region 66 and the largest small region, Region 7, completed their full 300-step erosion schedules. Checkpointed and uninterrupted Region 66 runs match exactly in final float64 terrain and numerical histories. The serial child finishes the remaining 61 regions, then resumes Region 121 at 94; parent Region 143 stays at 57 and northern at 31 meanwhile. Catalogue v50 retains arrays and journals. Whole fits, later terrain integration, review and hydrology remain.'
    runtime='**Runtime follow-up:** Contract v100 / SI-270–274. Small-growth controller '+str(launch['controller_pid'])+' starts held for a hash-bound RUN_RELEASE after delivery. It finishes61 regions, then alone releases HOLD_carrand_remaining_fine_v1 for Region121 controller40604 at94. Region121 is93/600; Region143 is57/600; northern is31/300. Do not release parents manually. Use the active child HOLD/ACK/RELEASE protocol at whole-region boundaries for intervening numerical work. Verify actual PID/start identities, pinned sources and newest receipts. Keep serial1,800-second/four-core/12decimalGB/256MiB limits and no automatic retry. All numerical failures stop the child and retain parent holds.'
    for name in DOCS[:4]:
        path=ROOT/'ChatGPT/world_model'/name
        with path.open(encoding='utf-8',newline='') as f:text=f.read()
        text,n=re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',status,text);assert n==1
        text=re.sub(r'\[integrity catalogue v\d+\]\(<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_data_preservation_v\d+\.json>\)',
            '[integrity catalogue v50](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_data_preservation_v50.json>)',text)
        if name=='HANDOFF_CARRAND_PILOT.md':text,n=re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',runtime,text);assert n==1
        with path.open('w',encoding='utf-8',newline='') as f:f.write(text)
    audit=f'''

## SI-270: complete original working grids for all smaller regions

All63 regions now have saved original rows-up start fields, distinct ownership/outlets, registered geometry fingerprints and all four erosion parameter arrays. The inherited300-step schedule and uplift scale2 are unchanged. Independent original-driver AST replay passes {fine['regional_checks']:,} checks over all7,724,800 working cells. Region121 advanced through93 before acknowledging the boundary hold for94; no active worker was interrupted.

Region66's four movable native shore-floor constraints produce28 working-cell bounds. The actual original dtype/positive-return operation preserves them on the simultaneous limiting surface, with minimum native float32 margin {progress['working_grids']['limiting_native_float32_margin_m']:.12f}m. No starting terrain was raised. The other62 regions have no movable floor bounds. Every dry-bank/nonoutlet, parameter and ownership check remains; only Region121's inapplicable18-outlet-repair comparison was removed from the general verifier. Parameter batch receipts bind the actual per-region controls, rather than pretending each is a separate process receipt.

## SI-271: full300-step erosion and exact whole-schedule comparison

Region66 completed its original300-step erosion schedule with the active floor-aware engine and six immutable50-step checkpoints. All histories, pit baselines and numerical ledgers are retained. A fresh independent run executes all300 steps uninterrupted. The comparison passes {len(comparison['checks'])} checks: maximum final float64 terrain difference0m, original pits and crest histories exact, every numerical per-step ledger field identical. Only elapsed seconds are excluded. This is an actual whole-region whole-schedule comparison, not a zero-step or input-only proof.

The largest small region,7, also completed300 steps over {b['model_cells']:,} model cells with {b['diffusion_substeps']} diffusion substeps. Its bounded job took {progress['raw_growth']['largest_job_seconds']:.3f}s with reported peak memory {progress['raw_growth']['largest_peak_bytes']:,}bytes. It has no movable floor and uses the original no-floor engine delegate. Six full float64 checkpoints, complete histories and all sediment ledger checks pass. Whole-group fitting and final native terrain are still pending.

## SI-272: scoped profile refusal and correction

The first full-schedule profile was refused by the unchanged execution-policy validator because the required preceding-stage names were missing. No runnable profile or numerical worker was produced; its dependency file and refusal record remain. Builderv2 explicitly binds the actual completed native-source, native-preparation, resampling and checkpoint proofs under the required names. No stage gate, resource bound, numerical source or author terrain choice was relaxed. One read-only navigation miss used an abbreviated nonexistent fine-verifier filename and was corrected from the file inventory.

## SI-273: full smaller-region continuation and parent release

New controller{launch['controller_pid']} is initially held for RUN_RELEASE after delivery. It runs the remaining61 regions largest first, one fresh bounded300-step job each, with unchanged50-step immutable journals. The measured largest pilot fits the existing30-minute limit. Before every job it checks pinned sources, the actual Region121 parent process/creation time, exact parent hold and disk reservation for all remaining maximum-budget outputs. Any preparation, numerical or verification failure creates STOPPED and leaves all parent holds intact; no automatic retry.

After all63 regions are complete, the child publishes a complete manifest and atomically releases only Region121's exact remaining-fine hold for94. Region121 completion600 releases Region143 at58, whose completion600 releases northern at32. The child accepts cooperative holds between complete region jobs. Neither completed growth nor controller success implies whole fits, completed terrain, visual approval or hydrology.

## SI-274: preservation and outstanding integration

Cataloguev50 independently verifies {pres['summary']['asset_count']:,} assets / {pres['summary']['bytes']:,} bytes. All3,377 previous assets and both original inputs remain exact. It covers all working-grid/parameter/rounding arrays, Region66's two complete runs, Region7's complete run and Region121 checkpoints75–93. The prior parser incidents remain recorded; successful integrity checks do not establish their root cause or an independent backup.

Next: finish remaining raw growth and51 whole fitting groups, native return and source lake-ID migration; actual receiving carve with complete-context controls; glacial/seam/interior/integrity stages and land/river/island joins; final review plates; catchments, forcing, separate lake/system ledgers and hydraulic/tailwater validation; representative reuse proof. The full author-approved geography remains authoritative and the goal active.
'''
    with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('a',encoding='utf-8',newline='') as f:f.write(audit)
    with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('a',encoding='utf-8',newline='') as f:
        f.write('\n\n## 13 October: working grids complete; full smaller-region erosion underway\n\nContractv100 / SI-270–274. All63 working grids verified; Regions66/7 completed300 steps; checkpointed/uninterrupted Region66 exact. Child controller'+str(launch['controller_pid'])+' awaits RUN_RELEASE after delivery, then finishes61 regions and alone releases Region12194. Parent holds remain until successful child completion. Cataloguev50 retains all arrays and histories.\n')
    print(json.dumps(dict(passed=True,contract='v100',working_grid_checks=fine['regional_checks'],comparison_checks=len(comparison['checks']),assets=pres['summary']['asset_count'])))


def delivery():
    old=read(P+'carrand_system_contract_v99.json');new=read(P+'carrand_system_contract_v100.json')
    for key in old.keys()-{'status','supersedes','next_work','data_retention'}:assert old[key]==new[key],key
    progress=read(new['small_growth_progress_v100']['path']);catalogue=read(new['data_retention']['audit']['path'])
    for r in [*catalogue['assets'],*catalogue['original_inputs']]:bound(r)
    chain_checks()
    fresh=set(subprocess.check_output(['git','-c','core.quotepath=false','ls-files','--others','--exclude-standard'],cwd=ROOT,text=True,encoding='utf-8').splitlines())
    files={T+n for n in TOOLS}|{'ChatGPT/world_model/'+n for n in DOCS}
    files|={P+'carrand_system_contract_v100.json',E+'carrand_small_growth_progress_v1.json',E+'carrand_data_preservation_v50.json',
        E+'carrand_small_growth_profile_refusal_v1.json',P+'carrand_small_region_066_full_c050_v1_dependencies.json',
        E+'carrand_small_growth_chain_v1_launch.json',CHAIN+'START.json'}
    for row in progress['jobs']:
        bound(row['receipt']);rp=row['receipt']['path'];files.add(rp);stem=(ROOT/rp).stem
        for suffix in ('.json','_dependencies.json'):
            p=P+stem+suffix
            if (ROOT/p).is_file():files.add(p)
        for path in (ROOT/E/(stem+'.work')).rglob('*'):
            q=path.relative_to(ROOT).as_posix()
            if path.is_file() and q in fresh:files.add(q)
        for snapshot in read(E+stem+'.work/start.json')['snapshots']:
            q=(ROOT/snapshot['stored']).relative_to(ROOT).as_posix()
            if q in fresh:files.add(q)
    for q in fresh:
        if q.startswith(PARENT) and q.endswith('.json'):
            name=q.rsplit('/',1)[-1]
            if name.startswith(('HOLD_','ACK_')) or (name.startswith('STEP_') and int(name.split('_')[1])<=93):files.add(q)
    dest=E+'carrand_small_growth_delivery_v1.json';files.add(dest);count=0
    for p in sorted(files-{dest}):
        path=ROOT/p;assert path.is_file() and path.suffix.lower() not in ('.npz','.npy','.bin','.png','.jpg'),p
        if path.suffix=='.py':ast.parse(path.read_text(encoding='utf-8-sig'),filename=p);count+=1
        if path.suffix=='.json':
            identity=ref(p);raw=path.read_bytes();decoder=json.JSONDecoder();decoder.parse_string=json.decoder.py_scanstring
            decoder.scan_once=json.scanner.py_make_scanner(decoder)
            try:decoder.decode(raw.decode('utf-8-sig'))
            except (ValueError,UnicodeError) as error:raise RuntimeError(json.dumps(dict(path=p,identity=identity,error=str(error)))) from error
            import hashlib
            assert len(raw)==identity['bytes'] and hashlib.sha256(raw).hexdigest()==identity['sha256'] and ref(p)==identity,p
    save(dest,dict(passed=True,contract=ref(P+'carrand_system_contract_v100.json'),progress=new['small_growth_progress_v100'],
        assets_reverified=catalogue['summary']['asset_count'],python_sources_parsed=count,files_to_stage=sorted(files),
        scope='All63 working grids, full Region66/7 schedules and exact comparison, Region12175–93. Serial child held for delivery. Mutable controller logs excluded.'))
    print(json.dumps(dict(passed=True,files=len(files),python_sources_parsed=count)))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['record','delivery']);record() if p.parse_args().stage=='record' else delivery()
