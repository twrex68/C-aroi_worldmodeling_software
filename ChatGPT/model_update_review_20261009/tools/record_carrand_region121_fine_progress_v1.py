"""Record the dry-bank defect, source correction and complete working-grid proof."""
import argparse
import ast
import copy
from datetime import datetime, timezone
import json
import re
import subprocess
from prepare_carrand_region143_context_v3 import ROOT, P, E, T, read, ref, save
from record_carrand_time_and_context_progress_v1 import job
from record_carrand_region121_saddle_progress_v1 import DOCS, live_sources
from launch_carrand_scoped_worker_v5 import bound

TOOLS=('prepare_carrand_region121_geometry_v1.py','prepare_carrand_region121_fine_v1.py',
       'prepare_carrand_region121_fine_v2.py','prepare_carrand_region121_fine_v3.py',
       'build_carrand_fit_region_fine_start_v3.py','build_carrand_fit_region_fine_start_v4.py',
       'verify_carrand_fit_region_fine_grid_v3.py','verify_carrand_fit_region_fine_grid_v4.py',
       'saral_driver_controls_v2.py','make_saral_driver_v48.py','prepare_saral_driver_dry_outlets_v1.py',
       'verify_saral_driver_dry_outlets_v1.py','record_carrand_region121_fine_progress_v1.py')
DRIVER='ChatGPT/model_update_review_20261009/terrain_candidates_v2/l3_mountain_lem_v48_saral.py'
STEMS=['carrand_fit_region_121_geometry_v1','carrand_fit_region_121_fine_start_v1','saral_driver_dry_outlets_verified_v1']
STEMS+=['carrand_fit_region_121_'+s+'_v3' for s in ('fine_start','fine_k','fine_d','fine_u','fine_acc','return_rounding','fine_verified')]
STEMS+=['carrand_fit_region_143_segment_%03d_v2'%i for i in range(42,53)]


def record():
    jobs=[job(s) for s in STEMS];assert [i for i,j in enumerate(jobs) if not j['passed']]==[1]
    geo,failed,proof,start=[read(jobs[i]['control']['path']) for i in (0,1,2,3)]
    verified=read(jobs[9]['control']['path']);assert verified['full_resampling_verified'] and all(verified['checks'].values())
    assert failed['native_inner_bank_outlets']==12 and failed['model_inner_bank_outlets']==18
    assert start['native_inner_bank_outlets']==start['model_inner_bank_outlets']==0
    assert verified['checks']['only_eighteen_protected_bank_outlets_removed']
    pres=read(E+'carrand_data_preservation_v45.json');assert pres['passed']
    ack=read(E+'carrand_region143_growth_chain_v1/ACK_carrand_region121_fine_v1.json')
    assert ack['next_step']==53 and not ack['worker_active'];live_sources()
    refusal=dict(schema='carrand-profile-build-refusal-v1',stage='Profile construction before worker launch',
        error='ValueError: Named preceding-stage receipts required',
        cause='Builder v2 used source and preparation as gate names instead of required native_source and driver_preparation.',
        preserved_builder=ref(T+'prepare_carrand_region121_fine_v2.py'),
        preserved_partial_dependency_manifest=ref(P+'carrand_fit_region_121_fine_start_v2_dependencies.json'),
        correction=ref(T+'prepare_carrand_region121_fine_v3.py'),numerical_worker_started=False,
        numerical_attempt_retried=False,failed_profile_published=False)
    save(E+'carrand_region121_fine_profile_refusal_v1.json',refusal)
    progress=dict(schema='carrand-region121-fine-progress-v1',written_utc=datetime.now(timezone.utc).isoformat(),jobs=jobs,
        previous_goal_turn_classification='Progress: complete native preparation delivered as v94; regional growth resumed and reached step 52.',
        profile_refusal=ref(E+'carrand_region121_fine_profile_refusal_v1.json'),
        geometry=dict(control=jobs[0]['control'],model_shape=geo['model_shape'],model_cells=geo['model_cells'],
            pre_sediment_memory_lower_bound_bytes=geo['inherited_pre_sediment_memory_lower_bound_bytes'],
            full_growth_memory_measured=False),
        correction=dict(driver=ref(DRIVER),verification=jobs[2]['control'],checks=len(proof['checks']),
            native_bank_outlets_removed=12,model_bank_outlets_removed=18,all_five_branches_proved=True,
            no_control_path_exact=True,original_native_preparation_unchanged=True,zero_step_probe_not_erosion=True,
            existing_live_controllers_unchanged=True),
        full_fine_grid=dict(verification=jobs[9]['control'],checks=len(verified['checks']),
            native_inner_bank_cells=start['native_inner_bank_cells'],model_inner_bank_cells=start['model_inner_bank_cells'],
            model_cells=start['model_cells'],model_owned_cells=start['model_owned_cells'],
            every_nonoutlet_payload_field_unchanged=True,all_four_original_growth_parameters_verified=True,
            inherited_steps=verified['inherited_tile_steps'],erosion_started=False),
        preservation=dict(catalogue=ref(E+'carrand_data_preservation_v45.json'),**pres['summary'],
            stable_region143_step=52,stable_northern_step=31,stable_region12_step=2,independent_backup_verified=False),
        continuation=dict(controller_pid=4500,creation_filetime=134363345526766463,hold=ack['hold'],next_step=53,
            northern_remains_held=True,release_only_after_delivery=True,
            region121_next='Full-region v48 first growth step and exact checkpoint recovery, then remaining 600-step schedule and whole fits.'),
        estimate=dict(scope='Carrand terrain/hydrology pilot plus representative transfer proof; excludes world rollout',
            work_remaining_percent=[50,60],benchmarked_growth_remaining_hours=[23,30],
            provisional_further_days=[4,10],excludes_review_waits=True,confidence='Low: downstream stages and Region121 growth not fully benchmarked'),
        new_author_decision_needed=False,no_new_native_fault=True,terrain_complete=False,hydrology_complete=False)
    dest=E+'carrand_region121_fine_progress_v1.json';save(dest,progress)
    oldpath=P+'carrand_system_contract_v94.json';old=read(oldpath);new=copy.deepcopy(old)
    new.update(supersedes=ref(oldpath),region121_fine_progress_v95=ref(dest),
        status='Region121 actual geometry and complete fine grid pass with v48 dry-bank outlet protection. Original heights and every nonoutlet payload field unchanged. Region143 held at 52/600, resumes53 after delivery; northern31/300, Region12 2/300. Region121 erosion, whole fits, terrain integration and hydrology remain.')
    new['data_retention']['previous_audit']=old['data_retention']['audit'];new['data_retention']['audit']=progress['preservation']['catalogue']
    new['next_work'][0]='Release only HOLD_carrand_region121_fine_v1 after stable delivery to resume existing regional controller4500 at53. Northern28784 remains held until regional completion. Region121 now uses v48 dry-outlet correction with fine_verified_v3; prove full-region growth and recovery next, followed by600 original raw steps and whole fits. Do not reuse failed fine_start_v1. Keep existing live controllers and their pinned v47 sources unchanged. All numerical jobs serial, bounded, single attempt.'
    new['next_work'][-1]='Catalogue v45 verifies1660 assets including failed fine start, twenty five-branch proof payloads, corrected full-grid arrays and regional checkpoints42-52. No prior array or source input changed. Preserve profile-construction refusal separately; no numerical worker ran for that refused profile. Independent backup remains unverified.'
    save(P+'carrand_system_contract_v95.json',new)
    status='**Current Saral integration:** [Contract v95](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v95.json>) binds Region121 complete 5,000,246-cell working-grid verification. Source candidate v48 removes12 native /18 model dry-bank outlet flags; every other saved start field and all native bank targets remain exact. All50 independent full-grid checks pass. Region143 is preserved at52/600 and resumes53 after delivery; northern31/300 and Region12 2/300. Catalogue v45 preserves all attempts. Region121 growth/recovery, remaining erosion/fits, terrain integration, review and hydrology remain.'
    runtime='**Runtime follow-up:** Contract v95 / SI-247-250. Existing regional controller4500 (creation FILETIME134363345526766463) is held at52/600. Release only HOLD_carrand_region121_fine_v1 after delivery; next53. Northern28784 remains held at31 until regional completion. Recheck process identities and newest releases before acting. Use Region121 fine_verified_v3 and source v48 for its first growth/recovery proof; approved fixed-bank targets remain exact. Do not modify pinned live-controller sources. Limits remain1800 seconds /4 cores /12 decimal GB /256 MiB per serial job; no automatic retry.'
    for name in DOCS[:4]:
        path=ROOT/'ChatGPT/world_model'/name
        with path.open(encoding='utf-8',newline='') as f:text=f.read()
        text,count=re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',status,text);assert count==1
        text=re.sub(r'\[integrity catalogue v\d+\]\(<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_data_preservation_v\d+\.json>\)',
            '[integrity catalogue v45](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_data_preservation_v45.json>)',text)
        if name=='HANDOFF_CARRAND_PILOT.md':
            text,count=re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',runtime,text);assert count==1
        with path.open('w',encoding='utf-8',newline='') as f:f.write(text)
    audit=f'''

## SI-247: actual Region 121 fine geometry and dry-bank boundary defect

The previous milestone delivered complete native preparation. Regional erosion advanced to 52/600, then acknowledged a cooperative hold before 53; northern remains31/300 and Region12 2/300. Actual geometry is2150 by1531 native cells, resampled by the original rows-up factor1.5191174507184786 to3266 by1531 (5,000,246 cells). The inherited pre-sediment memory lower bound is1,184,381,600 bytes; this is not a measured growth peak.

The first full fine-start attempt correctly failed two explicit bank gates: inherited native-edge seeding turned12 fixed dry-bank cells into outlets, becoming18 on the model grid. All other checks passed, including approved heights. The failed receipt and payload remain immutable. This was an inherited boundary-rule defect, not approval to change bank geometry.

## SI-248: source correction and exact five-branch proof

Version48 and controls helper v2 exclude fixed dry controls after native and each model-edge seeding. Wet controls remain outlets. Jobs with dry controls receive a distinct checkpoint signature. Existing v47 sources and live controllers remain untouched. A bounded probe runs the actual old/new tile function across native, rows-up, columns-down, columns-up and rows-down branches; {len(proof['checks'])} checks pass. The no-control path and every non-outlet growth operand remain exact, original native preparation is unchanged, fixed targets restore exactly and signatures differ as intended. Twenty case payloads are retained. The growth function in this probe only returns its input: this is a zero-step driver proof, not erosion.

## SI-249: corrected full grid, metadata refusal and independent replay

Builder v2 was refused before worker launch because prerequisite labels used source/preparation rather than native_source/driver_preparation. Its source and partial dependency manifest are retained. Builder v3 fixes only those labels and uses a fresh generation. No failed numerical job was automatically retried and no native fault occurred.

Corrected start, four growth parameters, dtype return and independent verification pass. All {len(verified['checks'])} full-grid checks are green. Actual v48 driver statements reproduce every saved start/membership/outlet/geometry field and all four growth arguments. Comparison with the failed attempt proves only18 outlet flags changed; all other NPZ fields, including authoritative float64 bank targets, are exact. All6,826 native banks and10,358 model banks remain held and nonoutlets. Region121 has no movable native-floor constraints; none were invented. Original schedule remains600 steps. Growth/recovery has not yet run.

## SI-250: preservation, completion estimate and continuation

Catalogue v45 preserves {pres['summary']['asset_count']:,} assets / {pres['summary']['bytes']:,} bytes. All1,611 v44 assets and both original inputs match. Regional checkpoints42-52, failed and corrected starts, all proof arrays and provenance are retained. This is integrity verification, not independent backup.

At the author's status request, estimate50-60% of the complete Carrand terrain/hydrology pilot remains, including representative other-plate transfer proof. Three benchmarked growth sequences alone require approximately23-30 further serial compute hours. Provisionally allow4-10 more days of continued work plus author review waits; Region121 growth and downstream stages are not fully benchmarked, so confidence is low. Whole-world rollout is excluded. Remaining work includes erosion and whole fits, river/lake/tributary/falls/island integration, banks and mountain joins, visual review, catchments and forcing, separate lake/system balances, hydraulic capacities and downstream water levels, and reuse proof.

After stable delivery release only the exact regional fine-grid hold to resume53; never release northern directly. Region121 next needs a full-region v48 growth step and exact checkpoint recovery, then its full schedule and fitting. No new terrain decision is needed at this numerical milestone.
'''
    with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('a',encoding='utf-8',newline='') as f:f.write(audit)
    with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('a',encoding='utf-8',newline='') as f:
        f.write('\n\n## 12 October: Region121 fine grid and dry-bank correction verified\n\nContract v95 / SI-247-250. Source v48 prevents fixed dry-bank outlets in all five tile branches. Full5,000,246-cell fine grid passes50 checks with only18 outlet flags changed. Use fine_verified_v3 for first growth/recovery. Region143 held52/600: release only carrand_region121_fine_v1 after delivery to resume53. Northern stays31/300 and Region12 2/300. Catalogue v45 preserves every array and failed attempt.\n')
    print(json.dumps(dict(passed=True,contract='v95',checks=len(verified['checks']),assets=pres['summary']['asset_count'])))


def delivery():
    old=read(P+'carrand_system_contract_v94.json');new=read(P+'carrand_system_contract_v95.json')
    for k in old.keys()-{'status','supersedes','next_work','data_retention'}:assert old[k]==new[k],k
    progress=read(new['region121_fine_progress_v95']['path']);catalogue=read(new['data_retention']['audit']['path'])
    for r in [*catalogue['assets'],*catalogue['original_inputs']]:bound(r)
    live_sources()
    fresh=set(subprocess.check_output(['git','-c','core.quotepath=false','ls-files','--others','--exclude-standard'],cwd=ROOT,text=True,encoding='utf-8').splitlines())
    files={T+n for n in TOOLS}|{'ChatGPT/world_model/'+n for n in DOCS}|{DRIVER}
    files|={P+'carrand_system_contract_v95.json',E+'carrand_region121_fine_progress_v1.json',E+'carrand_data_preservation_v45.json',E+'carrand_region121_fine_profile_refusal_v1.json',P+'carrand_fit_region_121_fine_start_v2_dependencies.json'}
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
        if q.startswith(E+'carrand_region143_growth_chain_v1/') and q.endswith('.json'):
            name=q.rsplit('/',1)[-1]
            if name.startswith(('HOLD_','ACK_')) or (name.startswith('STEP_') and int(name.split('_')[1])<=52):files.add(q)
    dest=E+'carrand_region121_fine_delivery_v1.json';files.add(dest);count=0
    for p in sorted(files-{dest}):
        path=ROOT/p;assert path.is_file() and path.suffix.lower() not in ('.npz','.npy','.bin','.png','.jpg'),p
        if path.suffix=='.py':ast.parse(path.read_text(encoding='utf-8-sig'),filename=p);count+=1
        if path.suffix=='.json':read(p)
    save(dest,dict(passed=True,contract=ref(P+'carrand_system_contract_v95.json'),progress=new['region121_fine_progress_v95'],
        assets_reverified=catalogue['summary']['asset_count'],python_sources_parsed=count,files_to_stage=sorted(files),
        scope='Stable Region121 full fine-grid proof and regional steps42-52. Mutable controller logs excluded.'))
    print(json.dumps(dict(passed=True,files=len(files),python_sources_parsed=count)))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['record','delivery']);args=p.parse_args()
    record() if args.stage=='record' else delivery()
