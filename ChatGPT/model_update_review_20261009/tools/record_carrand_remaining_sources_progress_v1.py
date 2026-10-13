"""Record all remaining source regions without claiming completed driver terrain."""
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

CHAIN=E+'carrand_region121_growth_chain_v1/'
TOOLS=('plan_carrand_remaining_sources_v1.py','verify_carrand_remaining_sources_v1.py','prepare_carrand_remaining_sources_v1.py',
       'prepare_carrand_remaining_verification_v1.py','verify_carrand_fit_region_source_v5.py','verify_carrand_remaining_numeric_sources_v1.py',
       'record_carrand_remaining_sources_progress_v1.py')
STEMS=['carrand_remaining_source_plans_v1','carrand_remaining_source_plans_verified_v1']
STEMS+=['carrand_remaining_source_part_%02d_v1'%i for i in range(1,16)]
STEMS+=['carrand_remaining_numeric_sources_verified_v1']
STEMS+=['carrand_fit_region_121_segment_%03d_v1'%i for i in range(3,24)]


def record():
    jobs=[job(s) for s in STEMS];assert all(j['passed'] for j in jobs)
    plans=read(jobs[0]['control']['path']);planproof=read(jobs[1]['control']['path']);numeric=read(jobs[17]['control']['path'])
    assert numeric['complete_numeric_source_serialized'] and len(numeric['regions'])==63
    assert numeric['owned_cells']==plans['owned_cells']==687724
    assert numeric['source_cells']==plans['buffer_cells_including_overlaps']==2249341
    pres=read(E+'carrand_data_preservation_v47.json');assert pres['passed']
    ack=read(CHAIN+'ACK_carrand_remaining_sources_v1.json');assert ack['next_step']==24 and not ack['worker_active']
    check_chains()
    progress=dict(schema='carrand-remaining-sources-progress-v1',written_utc=datetime.now(timezone.utc).isoformat(),jobs=jobs,
        previous_goal_turn_classification='Progress: v96 delivered full Region121 growth/recovery and started its serial continuation. It advanced through23 before this cooperative hold.',
        source_plans=dict(control=jobs[0]['control'],verification=jobs[1]['control'],regions=63,independent_checks=len(planproof['checks']),
            source_cells=687724,owned_cells=687724,buffer_cells_including_overlaps=2249341,tiles=115,export_parts=15,
            all_ownership_separate=True,no_held_pass_contacts=True,no_approved_bank_or_valley_targets_in_buffers=True),
        complete_numeric_source=dict(control=jobs[17]['control'],region_controls=numeric['regions'],independent_source_checks=numeric['source_checks'],
            array_bytes=numeric['output_array_bytes'],original_source_equations_verified=True,separate_lake_ids_verified=True,
            every_actual_prior_overlap_checked=True,complete_numeric_source_serialized=True,full_driver_prepared=False),
        preservation=dict(catalogue=ref(E+'carrand_data_preservation_v47.json'),**pres['summary'],
            stable_region121_step=23,stable_region143_step=57,stable_northern_step=31,stable_region12_step=2,independent_backup_verified=False),
        continuation=dict(controller_pid=40604,creation_filetime=134363406031906880,hold=ack['hold'],next_step=24,
            release_only_after_delivery=True,parents_remain_held=True,
            next='Inspect actual driver preparation/support for all63 saved complete sources; prove nonlocal operands, geometry, resampling and growth. Whole fits and later stages remain.'),
        no_new_native_fault=True,new_author_decision_needed=False,terrain_complete=False,hydrology_complete=False)
    dest=E+'carrand_remaining_sources_progress_v1.json';save(dest,progress)
    oldpath=P+'carrand_system_contract_v96.json';old=read(oldpath);new=copy.deepcopy(old)
    new.update(supersedes=ref(oldpath),remaining_sources_progress_v97=ref(dest),
        status='All63 remaining fit-dependency regions now have independently verified separate complete numeric sources:687724 owned cells in2249341 buffer cells. Driver context/nonlocal preparation, geometry, growth and whole fits remain. Region121 held23/600 resumes24 after delivery; regional57/600 and northern31/300 stay held. Catalogue v47 preserves all arrays.')
    new['data_retention']['previous_audit']=old['data_retention']['audit'];new['data_retention']['audit']=progress['preservation']['catalogue']
    new['next_work'][0]='After stable delivery release only the exact HOLD_carrand_remaining_sources_v1 for Region121 controller40604 to resume24. Its completion at600 releases Region143 at58; regional completion releases northern at32. Do not manually release either parent while its child is active. All63 smaller source regions are now fully serialized and independently verified in carrand_remaining_numeric_sources_verified_v1; preserve their distinct controls/ownership. Next determine actual complete driver support, nonlocal donors, geometry and source-specific numerical preparation, then growth and whole fits. Region12 remains2/300.'
    new['next_work'][-1]='Catalogue v47 preserves all prior1673 assets unchanged, every remaining-region ownership/source array, all export/verification evidence and Region121 steps3-23. Later live outputs require a fresh catalogue. Retention is not an independent backup. No new native fault or automatic retry occurred.'
    save(P+'carrand_system_contract_v97.json',new)
    status='**Current Saral integration:** [Contract v97](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v97.json>) binds all 63 remaining fit-dependency regions as separate, independently verified complete numeric sources. They contain 687,724 owned cells in 2,249,341 buffer cells, with original source arithmetic, physical controls and lake identities checked. Driver preparation, nonlocal support, growth and whole fits remain. Region 121 resumes at 24 after delivery; its parent Region 143 remains at 57 and northern at 31. Catalogue v47 preserves all evidence. Final terrain integration, review and hydrology remain.'
    runtime='**Runtime follow-up:** Contract v97 / SI-255–258. Region 121 controller 40604 (FILETIME 134363406031906880) is held at 23/600 by HOLD_carrand_remaining_sources_v1; release only that exact hold after delivery to resume 24. Region 143 controller 4500 remains held at 57; northern 28784 remains held at 31. Child success at 600 releases regional; regional success at 600 releases northern. Verify actual process identities and newest results/releases before acting. Next read the complete numeric-source manifest for all 63 smaller regions; source completeness does not prove complete driver context. Keep all active source pins, serial jobs, 1,800-second / four-core / 12 decimal GB / 256 MiB policy and no automatic retry.'
    for name in DOCS[:4]:
        path=ROOT/'ChatGPT/world_model'/name
        with path.open(encoding='utf-8',newline='') as f:text=f.read()
        text,count=re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',status,text);assert count==1
        text=re.sub(r'\[integrity catalogue v\d+\]\(<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_data_preservation_v\d+\.json>\)',
            '[integrity catalogue v47](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_data_preservation_v47.json>)',text)
        if name=='HANDOFF_CARRAND_PILOT.md':
            text,count=re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',runtime,text);assert count==1
        with path.open('w',encoding='utf-8',newline='') as f:f.write(text)
    audit=f'''

## SI-255: every remaining fit dependency planned with separate ownership

The previous goal turn made progress: v96 proved full Region 121 growth and recovery and released its serial controller. It advanced to 23/600 before acknowledging this turn's checkpoint-boundary hold at 24. All three controller process identities were rechecked; no worker was interrupted. Guessed historical builder and log filenames were absent during read-only navigation; subsequent inspection used the actual inventories.

The current dependency inventory has 63 remaining regions after the four already prepared large regions. All 687,724 source cells remain owned: none meets a fixed physical control. Their 2,249,341 buffer cells include overlaps and remain separate per region. None touches a held pass, and their complete native-control packs contain no bank/valley targets in these buffers. The planner schedules 115 complete source tiles in 15 bounded exports. It preserves each ownership mask and all source-floor constraints separately.

## SI-256: independent ownership and physical-control proof

The independent planner verifier passes {len(planproof['checks'])} checks. Integer-disk dilation reproduces the original distance-based grouping; every original component, ownership cell, exclusion, native registration and floor value matches. Physical queries use a different batch size, and original native control packs independently confirm bank/valley/inner-bank membership. All owned regions are disjoint and every buffer cell is scheduled exactly once within its own region. Shared export batches are bookkeeping, not merged geographical masks.

## SI-257: complete source exports and independent arithmetic replay

All 15 source exports pass using the already verified final source reader, registered datum carry, current physical reader and complete native-priority packs. Export geometry does not replace the original Gaussian/nearest-source context. The new verification batch checks every region independently with the established source equations: relative processes, absolute height/reference carry, current physical values, fixed routing, distinct lake identities, positive source-domain membership, tile coverage and all actual overlaps with the preserved northern source. Disjoint buffers do not require an artificial overlap. The prior source is cached read-only across checks.

There are {numeric['source_checks']:,} passing regional source checks. Each region now has its own complete serialized source container; the combined new container size is {numeric['output_array_bytes']:,} bytes. Every one of the 687,724 owned cells and 2,249,341 buffer cells is accounted for. This completes source assembly, not actual driver preparation, nonlocal support, resampling, erosion or terrain fitting.

## SI-258: retained progress and continuation

Catalogue v47 independently verifies {pres['summary']['asset_count']:,} assets / {pres['summary']['bytes']:,} bytes, with all 1,673 prior assets and both original inputs unchanged. It preserves all 63 ownership masks, 115 exported source tiles, 63 complete source containers, independent evidence and Region 121 checkpoints 3–23. No new numerical failure, native fault or automatic retry occurred. Integrity verification is not a verified independent backup.

After delivery release only the exact remaining-sources hold for controller 40604 to resume 24. Do not release its regional or northern parents. Next inspect the original driver support requirements for each of the 63 complete sources, then prepare complete context/nonlocal operands, working geometry and full original growth. The 51 whole fitting groups, later terrain/carving/joins, author plates and hydrology remain open. No new author decision is needed for this source milestone.
'''
    with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('a',encoding='utf-8',newline='') as f:f.write(audit)
    with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('a',encoding='utf-8',newline='') as f:
        f.write('\n\n## 12 October: all remaining numeric sources verified\n\nContract v97 / SI-255–258. All 63 smaller fitting dependencies have separate verified numeric sources. Driver context, nonlocal preparation and growth remain. Region 121 controller 40604 is held at 23; release only carrand_remaining_sources_v1 after delivery to resume 24. Parent regional and northern holds stay intact. Catalogue v47 preserves every source array and checkpoint.\n')
    print(json.dumps(dict(passed=True,contract='v97',source_checks=numeric['source_checks'],assets=pres['summary']['asset_count'])))


def delivery():
    old=read(P+'carrand_system_contract_v96.json');new=read(P+'carrand_system_contract_v97.json')
    for k in old.keys()-{'status','supersedes','next_work','data_retention'}:assert old[k]==new[k],k
    progress=read(new['remaining_sources_progress_v97']['path']);catalogue=read(new['data_retention']['audit']['path'])
    for r in [*catalogue['assets'],*catalogue['original_inputs']]:bound(r)
    check_chains()
    fresh=set(subprocess.check_output(['git','-c','core.quotepath=false','ls-files','--others','--exclude-standard'],cwd=ROOT,text=True,encoding='utf-8').splitlines())
    files={T+n for n in TOOLS}|{'ChatGPT/world_model/'+n for n in DOCS}
    files|={P+'carrand_system_contract_v97.json',E+'carrand_remaining_sources_progress_v1.json',E+'carrand_data_preservation_v47.json'}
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
            if name.startswith(('HOLD_','ACK_')) or (name.startswith('STEP_') and int(name.split('_')[1])<=23):files.add(q)
    dest=E+'carrand_remaining_sources_delivery_v1.json';files.add(dest);count=0
    for p in sorted(files-{dest}):
        path=ROOT/p;assert path.is_file() and path.suffix.lower() not in ('.npz','.npy','.bin','.png','.jpg'),p
        if path.suffix=='.py':ast.parse(path.read_text(encoding='utf-8-sig'),filename=p);count+=1
        if path.suffix=='.json':read(p)
    save(dest,dict(passed=True,contract=ref(P+'carrand_system_contract_v97.json'),progress=new['remaining_sources_progress_v97'],
        assets_reverified=catalogue['summary']['asset_count'],python_sources_parsed=count,files_to_stage=sorted(files),
        scope='Stable complete source preparation for all63 remaining regions and Region121 steps3–23. Active mutable controller logs excluded.'))
    print(json.dumps(dict(passed=True,files=len(files),python_sources_parsed=count)))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['record','delivery']);a=p.parse_args();record() if a.stage=='record' else delivery()
