"""Preserve complete Region 121 land-priority source evidence and continuation."""
import argparse
import ast
import copy
from datetime import datetime,timezone
import json
import re
import subprocess
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,save
from record_carrand_time_and_context_progress_v1 import job
from launch_carrand_scoped_worker_v5 import bound

DOCS=('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md','RUN_CONTROL.md','SARAL_INTEGRATION_AUDIT_2026-10-11.md')
TOOLS=('prepare_carrand_region121_source_v1.py','prepare_carrand_region121_source_v2.py',
       'plan_carrand_fit_region_source_v3.py','plan_carrand_fit_region_source_v4.py',
       'verify_carrand_fit_region_source_v3.py','verify_carrand_fit_region_source_v4.py',
       'inspect_carrand_region121_land_controls_v1.py','verify_carrand_region121_land_carry_v1.py',
       'carrand_native_land_priority_v1.py','export_carrand_preparation_context_v3.py',
       'run_carrand_region121_source_chain_v1.py','record_carrand_region121_source_progress_v1.py')


def record():
    stems=['carrand_fit_region_121_source_plan_v1','carrand_region121_land_controls_v1','carrand_region121_land_carry_v1','carrand_fit_region_121_source_plan_v2']
    stems+=['carrand_fit_region_121_source_part_%02d_v2'%i for i in range(1,12)]
    stems+=['carrand_fit_region_121_source_verified_v2']
    stems+=['carrand_fit_region_143_segment_%03d_v2'%i for i in range(3,14)]
    jobs=[job(s) for s in stems]
    assert [i for i,j in enumerate(jobs) if not j['passed']]==[0]
    failed=read(jobs[0]['control']['path']);inventory=read(jobs[1]['control']['path']);prototype=read(jobs[2]['control']['path']);source=read(jobs[15]['control']['path'])
    assert source['passed'] and source['initial_region']==121 and source['complete_source_cells']==3321162
    assert source['fixed_inner_bank_cells']==6875 and source['movable_source_cells']==1048830
    pres=read(E+'carrand_data_preservation_v42.json');assert pres['passed']
    ack=read(E+'carrand_region143_growth_chain_v1/ACK_carrand_region121_source_v1.json');assert ack['next_step']==14 and not ack['worker_active']
    for chain in ('carrand_region143_growth_chain_v1','carrand_northern_growth_chain_v2'):
        assert not (ROOT/E/chain/'STOPPED.json').exists()
        for r in read(E+chain+'/START.json')['sources']:bound(r)
    evidence=dict(schema='carrand-region121-source-progress-v1',written_utc=datetime.now(timezone.utc).isoformat(),
        previous_goal_turn_classification='progress: preserved and committed v91 and resumed Region 143; actual steps continued.',jobs=jobs,
        failed_plan=dict(control=jobs[0]['control'],failed_checks=[k for k,v in failed['checks'].items() if not v],
            resolution='Do not omit approved land controls. Complete native-control inventory, source-priority operation and all-buffer source/routing verification now follow.'),
        inventory=dict(control=jobs[1]['control'],checks=len(inventory['checks']),measurements=inventory['measurements']),
        source_priority_prototype=dict(control=jobs[2]['control'],checks=len(prototype['checks']),measurements=prototype['measurements']),
        complete_source=dict(control=jobs[15]['control'],checks=len(source['checks']),cells=source['complete_source_cells'],
            movable_cells=source['movable_source_cells'],bank_controls=source['bank_controls'],valley_controls=source['valley_controls'],
            fixed_inner_bank_cells=source['fixed_inner_bank_cells'],shared_prior_source_cells=source['shared_prior_source_cells'],
            fixed_water_cells=source['fixed_water_cells'],held_passes=[r['label'] for r in source['held_pass_dependencies']],
            complete_absolute_carry_verified=True,relative_erosion_fields_unchanged=True,separate_water_and_lake_semantics_verified=True,
            absolute_fields_promoted_to_float64=True,prepared_driver_and_growth_pending=True),
        preservation=dict(catalogue=ref(E+'carrand_data_preservation_v42.json'),**pres['summary'],stable_region143_step=13,stable_northern_step=31,stable_region12_step=2,independent_backup_verified=False),
        continuation=dict(controller_pid=4500,start_utc='2026-10-13T03:09:12.6766463Z',next_step=14,
            hold=ack['hold'],release_only_after_stable_delivery=True,northern_controller_remains_held=True,
            region121_next='Carry all five held-saddle dependencies and fixed inner banks through preparation, complete-context donors, actual geometry and erosion. All post-saddle ownership and whole-fit membership must be re-proven.'),
        no_new_native_fault=True,new_geography_approval=False,terrain_complete=False,hydrology_complete=False)
    dest=E+'carrand_region121_source_progress_v1.json';save(dest,evidence)
    oldpath=P+'carrand_system_contract_v91.json';old=read(oldpath);new=copy.deepcopy(old)
    new.update(supersedes=ref(oldpath),region121_source_progress_v92=ref(dest),
        status='Complete Region 121 source buffer now carries approved Saral bank and valley targets with explicit fixed inner-bank routing. All numerical source/identity/shared-field checks pass. Region 143 is preserved through step 13 and resumes at 14 after delivery. Region 121 held-saddle preparation, remaining regional growth, whole fits, final terrain, review and hydrology remain.')
    new['data_retention']['previous_audit']=old['data_retention']['audit'];new['data_retention']['audit']=evidence['preservation']['catalogue']
    new['next_work'][0]='Release only the Region 143 HOLD_carrand_region121_source_v1 record after delivery, so existing controller 4500 resumes step 14. Keep northern controller 28784 held until Region 143 completes 600 raw steps. Continue the complete Region 121 source through its five held passes, complete context, protected inner banks, actual geometry and growth; do not reuse pre-saddle masks. Region 12 remains 2/300. Use cooperative checkpoint-boundary holds for any other numerical jobs; all jobs remain serial under policy v4 with stop-on-failure and no automatic retry.'
    new['next_work'][-1]='Catalogue v42 preserves the stable source milestone and all successful/failed attempts through regional step 13, northern step 31 and Region 12 step 2. Later outputs need a fresh catalogue. Preserve source fields, all arrays and provenance; independent backup and prior native-fault causes remain unverified.'
    save(P+'carrand_system_contract_v92.json',new)
    status=('**Current Saral integration:** [Contract v92](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v92.json>) '
            'binds the complete 3,321,162-cell Region 121 source, including 17,804 approved bank targets, all 1,062 valley targets and 6,875 fixed inner-bank cells. '
            'Relative erosion fields and shared northern source cells remain exact; 49 former erosion cells are correctly held as inner banks. '
            'Region 143 is preserved through step 13 and resumes at 14 after delivery. Catalogue v42 preserves every attempt. '
            'Held-saddle preparation, remaining growth, whole fits, final terrain, review and hydrology remain.')
    for name in DOCS[:4]:
        path=ROOT/'ChatGPT/world_model'/name
        with path.open(encoding='utf-8',newline='') as f:text=f.read()
        text,n=re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',status,text);assert n==1
        text=re.sub(r'\[integrity catalogue v\d+\]\(<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_data_preservation_v\d+\.json>\)',
            '[integrity catalogue v42](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_data_preservation_v42.json>)',text)
        if name=='HANDOFF_CARRAND_PILOT.md':
            runtime=('**Runtime follow-up:** Contract v92 / SI-232-235. Region 143 controller 4500 (start 2026-10-13T03:09:12.6766463Z) is held after step 13 for this stable delivery. '
                'Release only its HOLD_carrand_region121_source_v1.json after delivery; never release the northern hold directly while regional work is active. '
                'It continues 14-600, then releases northern controller 28784 after step 31. Inspect the actual live processes and newest receipts before acting; no automatic retry or stale restart. '
                'Region 121 complete source is verified with native bank/valley priority and fixed dry banks, but its five held passes and full driver preparation remain. '
                'Region 12 stays 2/300. Policy v4 remains 1800 seconds / four cores / 12 decimal GB / 256 MiB per serial job. Catalogue v42 covers stable arrays through Region 143 step 13.')
            text,n=re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',runtime,text);assert n==1
        with path.open('w',encoding='utf-8',newline='') as f:f.write(text)
    audit=f'''

## SI-232: Region 121 source admission correctly rejects missing Saral land priority

The previous goal turn made concrete progress: v91 was committed, its controller was released and Region 143 advanced to 13/600. Both existing controllers are live and cooperatively held, with the regional ACK requesting step 14 and the northern ACK requesting step 32. No worker was interrupted or restarted.

The first complete Region 121 source plan reproduced its component but failed the explicit no-unintegrated-bank/valley gate. This ordinary failed numerical attempt and its payload are retained. It intersects 35 current wet cells in the old source ownership. The old plain-region exporter is insufficient here; the gate was not bypassed and no incompatible source was exported.

## SI-233: complete physical inventory and exact approved native source priority

All 3,321,162 buffer cells were sampled. The {len(inventory['checks'])}-check inventory retains 72,622 physical contacts: 54,296 wet cells, 17,804 bank cells and 1,062 valley controls, with 540 bank/valley overlaps. All native contacts have their existing approved target. The analytic reader still reports 145 mean gates, but its exact native bank pack already contains the reconciled calibration values; no new mean is inferred. None is unclassified. Of the initial owned cells, 608 intersect bank targets, 1,025 intersect valley targets and 49 are fixed inner banks.

NativeLandPriority v1 applies the saved valley controls, then the saved bank targets with their established overlap priority. It shifts absolute start/ceiling/feature targets about the current reference while leaving relative erosion and source classification fields unchanged. Only approved inner banks are fixed. Absolute fields use float64 consistently across export parts; unchanged values stay exact. The full previously verified 17,982-cell Saral core passes {len(prototype['checks'])} checks against all 2,711 old bank controls, all 1,062 valley controls, the old fixed-bank mask, original fresh source and absolute-headroom algebra.

## SI-234: complete Region 121 source migration and independent verification

The new plan excludes 35 wet and 49 inner-bank cells from the original 1,048,914 source members, leaving 1,048,830 movable pre-saddle cells. All eleven export parts pass under unchanged resource limits. The new exporter carries native land priority after regional datum carry, marks inner banks protected and excludes them from water and outlet masks. It retains original source protect/outlet fields separately from effective driver routing.

The independent full-buffer verifier passes {len(source['checks'])} checks. It reconstructs original complete-context source fields and existing datum carry, replays absolute target equations without calling the new priority helper, checks every relative field, all physical water/bed values and separate lake IDs, the 6,875 fixed inner-bank cells and complete source ownership. All twenty prior fields match in the entire {source['shared_prior_source_cells']:,}-cell northern overlap. Every source tile and complete payload are retained, including explicit bank/valley targets, masks and source shifts. No terrain is yet grown in Region 121.

## SI-235: retained evidence and next integration boundary

Catalogue v42 preserves {pres['summary']['asset_count']:,} assets / {pres['summary']['bytes']:,} bytes and verifies all prior v41 assets unchanged. The failed plan, inventory, prototype, amended plan, eleven source exports, verification and regional steps 3-13 retain receipts and original source/configuration snapshots. No new native fault occurred. Read-only navigation encountered unsupported literal rg globs and a nonexistent legacy helper/log path; navigation was corrected without changing source or arrays.

After this stable delivery, release the exact regional hold so the same Region 143 controller resumes step 14. Northern remains held until the regional chain completes 600 steps. Region 121 still requires its five held-pass effects, post-saddle ownership and fixed-bank protection proofs, complete numerical operands and geometry before erosion. Whole fitting membership must respect physical fixed exclusions; no partial means or percentiles are admitted. Final terrain joins, review and hydrology remain open. No author decision is needed for this implementation of already approved controls.
'''
    with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('a',encoding='utf-8',newline='') as f:f.write(audit)
    with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('a',encoding='utf-8',newline='') as f:f.write('\n\n## 12 October: native Saral land priority in Region 121\n\nContract v92 / SI-232-235: complete source export and independent verification preserve bank/valley targets and explicit fixed inner-bank routing. Region 143 is held at 13/600 for delivery; release only its carrand_region121_source_v1 hold to resume 14. Northern stays held at 31/300; Region 12 stays 2/300. No native fault, retry or new terrain decision. Catalogue v42 covers this stable checkpoint; later growth outputs require a fresh audit.\n')
    print(json.dumps(dict(passed=True,contract='v92',checks=len(source['checks']),assets=pres['summary']['asset_count'])))


def delivery():
    old=read(P+'carrand_system_contract_v91.json');new=read(P+'carrand_system_contract_v92.json')
    for k in old.keys()-{'status','supersedes','next_work','data_retention'}:assert old[k]==new[k],k
    progress=read(new['region121_source_progress_v92']['path']);catalogue=read(new['data_retention']['audit']['path'])
    for r in [*catalogue['assets'],*catalogue['original_inputs']]:bound(r)
    fresh=set(subprocess.check_output(['git','-c','core.quotepath=false','ls-files','--others','--exclude-standard'],cwd=ROOT,text=True,encoding='utf-8').splitlines())
    files={T+n for n in TOOLS}|{'ChatGPT/world_model/'+n for n in DOCS}
    files|={P+'carrand_system_contract_v92.json',E+'carrand_region121_source_progress_v1.json',E+'carrand_data_preservation_v42.json'}
    for row in progress['jobs']:
        bound(row['receipt']);rp=row['receipt']['path'];files.add(rp);stem=(ROOT/rp).stem
        files.update(P+stem+s for s in ('.json','_dependencies.json'))
        for path in (ROOT/E/(stem+'.work')).rglob('*'):
            q=path.relative_to(ROOT).as_posix()
            if path.is_file() and q in fresh:files.add(q)
        for snap in read(E+stem+'.work/start.json')['snapshots']:
            q=(ROOT/snap['stored']).relative_to(ROOT).as_posix()
            if q in fresh:files.add(q)
    for q in fresh:
        if q.startswith(E+'carrand_region121_source_chain_v1/'):files.add(q)
        if q.startswith(E+'carrand_region143_growth_chain_v1/') and q.endswith('.json'):
            n=q.rsplit('/',1)[-1]
            if n.startswith(('HOLD_','ACK_')) or (n.startswith('STEP_') and int(n.split('_')[1])<=13):files.add(q)
    dest=E+'carrand_region121_source_delivery_v1.json';files.add(dest);count=0
    for p in sorted(files-{dest}):
        path=ROOT/p;assert path.is_file() and path.suffix.lower() not in ('.npz','.npy','.bin','.png','.jpg'),p
        if path.suffix=='.py':ast.parse(path.read_text(encoding='utf-8-sig'),filename=p);count+=1
        if path.suffix=='.json':read(p)
    save(dest,dict(passed=True,contract=ref(P+'carrand_system_contract_v92.json'),progress=new['region121_source_progress_v92'],
        assets_reverified=catalogue['summary']['asset_count'],python_sources_parsed=count,files_to_stage=sorted(files),
        scope='Stable Region 121 source milestone and regional steps 3-13 only. Active mutable logs excluded.'))
    print(json.dumps(dict(passed=True,files=len(files),python_sources_parsed=count)))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['record','delivery']);args=parser.parse_args()
    record() if args.stage=='record' else delivery()
