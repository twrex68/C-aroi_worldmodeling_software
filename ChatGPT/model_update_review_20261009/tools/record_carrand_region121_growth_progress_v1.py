"""Preserve full-region erosion, exact recovery and the serial continuation."""
import argparse
import ast
import copy
from datetime import datetime,timezone
import json
import re
import subprocess
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,save
from record_carrand_time_and_context_progress_v1 import job
from record_carrand_region121_saddle_progress_v1 import DOCS,live_sources
from launch_carrand_scoped_worker_v5 import bound

CHAIN=E+'carrand_region121_growth_chain_v1/'
TOOLS=('carrand_growth_bank_checks_v1.py','prepare_carrand_region121_growth_v1.py',
       'grow_carrand_fit_region_step_v3.py','verify_carrand_fit_region_recovery_v3.py','grow_carrand_fit_region_segment_v3.py',
       'prepare_carrand_region121_chain_v1.py','run_carrand_region121_growth_chain_v1.py','launch_carrand_region121_chain_v1.ps1',
       'record_carrand_region121_growth_progress_v1.py')
STEMS=['carrand_fit_region_121_growth_step_v1','carrand_fit_region_121_recovery_verified_v1','carrand_fit_region_121_segment_002_v1']
STEMS+=['carrand_fit_region_143_segment_%03d_v2'%i for i in range(53,58)]


def check_chains():
    live_sources()
    assert not (ROOT/CHAIN/'STOPPED.json').exists()
    for r in read(CHAIN+'START.json')['sources']:bound(r)


def record():
    jobs=[job(s) for s in STEMS];assert all(j['passed'] for j in jobs)
    first,recovery,second=[read(j['control']['path']) for j in jobs[:3]]
    assert second['completed_steps']==2 and second['inherited_total_steps']==600
    assert first['original_no_floor_delegate_calls']==second['original_no_floor_delegate_calls']==1
    assert recovery['full_size_checkpoint_recovery_verified'] and not recovery['second_full_step_completed']
    for c in (first,recovery,second):
        assert all(c['checks'].values()) and c['fixed_bank_cells']==10358
    launch=read(E+'carrand_region121_growth_chain_v1_launch.json');start=read(CHAIN+'START.json')
    assert launch['controller_pid']==start['controller_pid']==40604 and start['last_step']==600
    assert not (ROOT/CHAIN/'RUN_RELEASE.json').exists();check_chains()
    ack=read(E+'carrand_region143_growth_chain_v1/ACK_carrand_region121_growth_v1.json')
    assert ack['next_step']==58 and not ack['worker_active'] and start['regional_hold']==ack['hold']
    pres=read(E+'carrand_data_preservation_v46.json');assert pres['passed']
    progress=dict(schema='carrand-region121-growth-progress-v1',written_utc=datetime.now(timezone.utc).isoformat(),jobs=jobs,
        previous_goal_turn_classification='Progress: v95 working-grid and dry-bank correction passed, committed; regional erosion resumed and reached 57.',
        growth=dict(first=jobs[0],recovery=jobs[1],second=jobs[2],model_cells=second['model_cells'],
            completed_steps=2,inherited_steps=600,remaining_steps=598,protected_bank_cells=10358,
            first_checks=len(first['checks']),recovery_checks=len(recovery['checks']),second_checks=len(second['checks']),
            bank_heights_exact=True,bank_outlets_zero=True,held_cells_exact=True,sediment_ledger_balanced=True,
            exact_float64_checkpoint_and_next_step_entry=True,previous_history_and_ledger_preserved=True,
            active_floor_path=False,original_no_floor_delegate_verified=True,diffusion_volume_diagnostic_reported=False,
            full_size_uninterrupted_comparison_completed=False),
        controller=dict(launch=ref(E+'carrand_region121_growth_chain_v1_launch.json'),start=ref(CHAIN+'START.json'),
            pid=launch['controller_pid'],start_utc=launch['controller_start_utc'],parent_pid=4500,parent_creation_filetime=134363345526766463,
            parent_hold=ack['hold'],parent_next_step=58,first_step=3,last_step=600,initially_waits_for_RUN_RELEASE=True,
            serial=True,automatic_retry=False,on_success='Release Region143 at58; Region143 alone releases northern at32 after its600.',
            on_failure='Stop child and leave both parent holds in place; preserve failure, no automatic retry.',cooperative_boundary_holds=True),
        preservation=dict(catalogue=ref(E+'carrand_data_preservation_v46.json'),**pres['summary'],
            stable_region121_step=2,stable_region143_step=57,stable_northern_step=31,stable_region12_step=2,independent_backup_verified=False),
        estimate=dict(region121_remaining_compute_hours_at_two_measured_rates=[jobs[0]['seconds']*598/3600,jobs[2]['seconds']*598/3600],
            excludes_supervisor_overhead=True,extrapolation_only=True),
        no_new_native_fault=True,new_author_decision_needed=False,terrain_complete=False,whole_fits_complete=False,hydrology_complete=False)
    dest=E+'carrand_region121_growth_progress_v1.json';save(dest,progress)
    oldpath=P+'carrand_system_contract_v95.json';old=read(oldpath);new=copy.deepcopy(old)
    new.update(supersedes=ref(oldpath),region121_growth_progress_v96=ref(dest),
        status='Region121 completed two full-size erosion steps and exact fresh-process checkpoint recovery with all protected banks preserved. Serial controller40604 starts steps3-600 after delivery, then releases regional4500 at58; regional completion releases northern28784 at32. Region12 remains2/300. Catalogue v46 preserves all attempts. Whole fits, later terrain/carving/joins, review and hydrology remain.')
    new['data_retention']['previous_audit']=old['data_retention']['audit'];new['data_retention']['audit']=progress['preservation']['catalogue']
    new['next_work'][0]='After stable delivery, write the hash-bound RUN_RELEASE for Region121 controller40604. It completes steps3-600 serially, preserving each checkpoint and checking all10358 fixed banks, then releases the exact Region143 hold for4500 at58. Regional completion alone releases northern28784 at32. Do not release either parent manually while the child is active. Use the Region121 HOLD/ACK/RELEASE protocol for intervening numerical work. Region12 remains2/300; other complete fitting dependencies and all whole fits remain.'
    new['next_work'][-1]='Catalogue v46 preserves1673 assets including Region121 first/second growth and recovery plus regional53-57. All prior1660 assets and both original inputs unchanged. Later active outputs require a fresh catalogue. No independent backup or native-fault root cause claimed; preserve and stop on failure.'
    save(P+'carrand_system_contract_v96.json',new)
    status='**Current Saral integration:** [Contract v96](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v96.json>) binds two full Region 121 erosion steps and exact fresh-process checkpoint recovery on 5,000,246 model cells. All 10,358 fixed banks retain exact heights and remain nonoutlets. Controller 40604 continues steps 3–600 after delivery, then resumes Region 143 at 58; its completion resumes northern at 32. Region 12 remains 2/300. Catalogue v46 preserves 1,673 assets. Remaining growth, whole fits, terrain integration, review and hydrology remain.'
    runtime='**Runtime follow-up:** Contract v96 / SI-251–254. Child controller 40604 starts at 2026-10-13T04:50:03.1906880Z and initially awaits hash-bound RUN_RELEASE. Its parent Region 143 controller 4500 (FILETIME 134363345526766463) is held at 57; northern 28784 is held at 31. Child success at 600 releases only the exact regional growth hold; regional success at 600 releases northern. Do not manually release parents while the child is active. Recheck actual process identities, START pins and newest release/result records. Use child HOLD/ACK/RELEASE for serial intervening work. All sources pinned; limits remain 1,800 seconds / four cores / 12 decimal GB / 256 MiB, one attempt per job.'
    for name in DOCS[:4]:
        path=ROOT/'ChatGPT/world_model'/name
        with path.open(encoding='utf-8',newline='') as f:text=f.read()
        text,count=re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',status,text);assert count==1
        text=re.sub(r'\[integrity catalogue v\d+\]\(<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_data_preservation_v\d+\.json>\)',
            '[integrity catalogue v46](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_data_preservation_v46.json>)',text)
        if name=='HANDOFF_CARRAND_PILOT.md':
            text,count=re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',runtime,text);assert count==1
        with path.open('w',encoding='utf-8',newline='') as f:f.write(text)
    audit=f'''

## SI-251: full Region 121 erosion with explicit fixed-bank gates

The previous goal turn made progress: v95 delivered the complete fine-grid proof and resumed regional erosion. This continuation observed both parent processes alive with their recorded creation identities. Region 143 reached57/600, then acknowledged a cooperative boundary hold before58; no worker was interrupted. Northern remains31/300.

New versioned growth/recovery/segment workers preserve the existing numerical loader and engine path while adding explicit bank registration, nonownership, nonoutlet and exact-height gates. The first full5,000,246-cell erosion step passed {len(first['checks'])} checks in {jobs[0]['seconds']:.3f} seconds, with OS-reported peak job memory {jobs[0]['peak_memory_bytes']:,} bytes. All10,358 fixed model banks and all other held cells stayed exact; the sediment ledger balanced. This region has no movable floor constraints, so the original v7 delegate was actually used. Its absent diffusion-volume diagnostic is not invented or claimed measured.

## SI-252: fresh-process recovery and actual second step

The read-only recovery verifier passed {len(recovery['checks'])} checks. Every float64 state cell, geometry, parameter, ownership, outlet, floor, initial pit and signed history was exact at entry to the next erosion call; the original journal remained unchanged. This probe did not itself execute erosion. A separate second-step job then actually resumed from that exact parent, passing {len(second['checks'])} checks in {jobs[2]['seconds']:.3f} seconds at {jobs[2]['peak_memory_bytes']:,} peak bytes. Previous crest history, ledgers and pit baseline survived exactly, all protected banks remained fixed/nonoutlets, and the next checkpoint was preserved. A full-size uninterrupted-versus-resumed comparison is not claimed; the separate prior segmentation proof remains bound.

## SI-253: serial child continuation and exact parent release

Controller40604, launched hidden at2026-10-13T04:50:03.1906880Z, is initially held for a hash-bound RUN_RELEASE after delivery. It runs only the remaining original Region121 steps3–600, one fresh bounded attempt per step. Each result must pass all numerical and fixed-bank gates; parent checkpoint, commit and source identities are checked. The existing Region143 process must still be alive with FILETIME134363345526766463 and held for58. Disk reservation covers every remaining maximum-budget output. No concurrent numerical worker or automatic retry is authorized.

After successful step600 the child releases only HOLD_carrand_region121_growth_v1 for Region143. Region143 then resumes58 and alone releases northern32 when it completes. Failure leaves both parent holds intact and creates STOPPED evidence. Existing pinned controllers/sources are unchanged. The measured two-step Region121 rate suggests roughly1.8–2.1 further compute hours before overhead; this extrapolation covers raw growth only, not terrain completion.

## SI-254: retained milestone and next required work

Catalogue v46 independently verifies {pres['summary']['asset_count']:,} assets / {pres['summary']['bytes']:,} bytes, all1,660 prior assets unchanged and both original inputs intact. Region121 first/second float64 checkpoints and exact-recovery evidence plus regional steps53–57 are retained. No new fault or numerical refusal occurred. Integrity retention is not a verified independent backup.

After stable delivery release the child's RUN_RELEASE only. The next independent work remains other full fitting dependencies, whole fitted terrain, native return and source lake-ID migration, complete-context receiving carve, later terrain joins and recovery, visual plates, catchments/forcing, lake/system ledgers and hydrology. No new author decision is needed for this numerical continuation. The goal remains active.
'''
    with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('a',encoding='utf-8',newline='') as f:f.write(audit)
    with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('a',encoding='utf-8',newline='') as f:
        f.write('\n\n## 12 October: Region 121 full growth and recovery verified\n\nContract v96 / SI-251–254. Two full erosion steps preserve all fixed banks and exact float64 history. Child controller 40604 waits for RUN_RELEASE after delivery, then runs 3–600 serially and releases Region143 at58. Regional then releases northern at32 after its completion. Do not release parents independently; use child boundary holds for intervening numerical jobs. Catalogue v46 preserves all evidence.\n')
    print(json.dumps(dict(passed=True,contract='v96',growth_checks=len(first['checks']),recovery_checks=len(recovery['checks']),second_checks=len(second['checks']),assets=pres['summary']['asset_count'])))


def delivery():
    old=read(P+'carrand_system_contract_v95.json');new=read(P+'carrand_system_contract_v96.json')
    for k in old.keys()-{'status','supersedes','next_work','data_retention'}:assert old[k]==new[k],k
    progress=read(new['region121_growth_progress_v96']['path']);catalogue=read(new['data_retention']['audit']['path'])
    for r in [*catalogue['assets'],*catalogue['original_inputs']]:bound(r)
    check_chains()
    fresh=set(subprocess.check_output(['git','-c','core.quotepath=false','ls-files','--others','--exclude-standard'],cwd=ROOT,text=True,encoding='utf-8').splitlines())
    files={T+n for n in TOOLS}|{'ChatGPT/world_model/'+n for n in DOCS}
    files|={P+'carrand_system_contract_v96.json',E+'carrand_region121_growth_progress_v1.json',E+'carrand_data_preservation_v46.json',
            E+'carrand_region121_growth_chain_v1_launch.json',CHAIN+'START.json'}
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
            if name.startswith(('HOLD_','ACK_')) or (name.startswith('STEP_') and int(name.split('_')[1])<=57):files.add(q)
    dest=E+'carrand_region121_growth_delivery_v1.json';files.add(dest);count=0
    for p in sorted(files-{dest}):
        path=ROOT/p;assert path.is_file() and path.suffix.lower() not in ('.npz','.npy','.bin','.png','.jpg'),p
        if path.suffix=='.py':ast.parse(path.read_text(encoding='utf-8-sig'),filename=p);count+=1
        if path.suffix=='.json':read(p)
    save(dest,dict(passed=True,contract=ref(P+'carrand_system_contract_v96.json'),progress=new['region121_growth_progress_v96'],
        assets_reverified=catalogue['summary']['asset_count'],python_sources_parsed=count,files_to_stage=sorted(files),
        scope='Stable Region121 steps1–2 and recovery; regional53–57. Controller launch held for delivery; mutable logs excluded.'))
    print(json.dumps(dict(passed=True,files=len(files),python_sources_parsed=count)))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['record','delivery']);args=p.parse_args()
    record() if args.stage=='record' else delivery()
