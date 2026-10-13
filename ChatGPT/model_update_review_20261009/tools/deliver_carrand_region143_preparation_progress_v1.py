"""Verify and enumerate the stable v90 delivery, excluding later active output."""
import ast
from datetime import datetime,timezone
import json
import subprocess
from prepare_carrand_region143_context_v3 import ROOT,read,ref,save,P,E,T
from launch_carrand_scoped_worker_v5 import bound,validate_policy


def main():
    old=read(P+'carrand_system_contract_v89.json');new=read(P+'carrand_system_contract_v90.json')
    changed={'status','supersedes','current_terrain_reader','data_retention','next_work'}
    for key in old.keys()-changed:assert old[key]==new[key],key
    assert new['previous_terrain_reader_v89']==old['current_terrain_reader']
    finding=read(bound(new['region143_preparation_progress_v90']).relative_to(ROOT).as_posix())
    assert finding['preparation']['full_region_native_preparation_verified'] and not finding['terrain_complete']
    assert finding['preparation']['inherited_steps']==600 and finding['preparation']['inherited_upland_scale']==1
    validate_policy(read(P+'carrand_fit_region_143_preparation_verified_v2.json'))
    pres=read(bound(new['data_retention']['audit']).relative_to(ROOT).as_posix());assert pres['passed']
    for r in [*pres['assets'],*pres['original_inputs']]:bound(r)
    for r in read(E+'carrand_northern_growth_chain_v2/START.json')['sources']:bound(r)
    fresh=set(subprocess.check_output(['git','-c','core.quotepath=false','ls-files','--others','--exclude-standard'],cwd=ROOT,text=True,encoding='utf-8').splitlines())
    files=set()
    names=('audit_carrand_preservation_v26.ps1','build_carrand_fit_region_noise_v2.py','build_carrand_fit_region_preparation_v2.py',
        'build_carrand_pocket_bed_v1.py','carrand_fit_region_native_preparation_v2.py','carrand_saral_terrain_reader_v14.py',
        'complete_carrand_region143_donors_v1.py','export_carrand_preparation_context_v2.py','inspect_carrand_pocket_support_v1.py',
        'prepare_carrand_pocket_jobs_v1.py','prepare_carrand_pocket_jobs_v2.py','prepare_carrand_region143_context_v4.py',
        'prepare_carrand_region143_donor_check_v1.py','prepare_carrand_region143_donors_v1.py','prepare_carrand_region143_geometry_v1.py',
        'prepare_carrand_region143_noise_v2.py','prepare_carrand_region143_preparation_v2.py','verify_carrand_fit_region_preparation_v2.py',
        'verify_carrand_pocket_bed_v1.py','verify_carrand_region143_donors_v1.py','record_carrand_region143_preparation_progress_v1.py',
        'deliver_carrand_region143_preparation_progress_v1.py')
    for name in names:files.add(T+name)
    for name in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md','RUN_CONTROL.md','SARAL_INTEGRATION_AUDIT_2026-10-11.md'):
        files.add('ChatGPT/world_model/'+name)
    for name in ('carrand_system_contract_v90.json','carrand_saral_terrain_v17.json'):files.add(P+name)
    for name in ('carrand_data_preservation_v38.json','carrand_data_preservation_v39.json','carrand_data_preservation_v40.json',
                 'carrand_status_estimate_20261012_v1.json','carrand_region143_preparation_progress_v1.json'):files.add(E+name)
    for row in finding['jobs']:
        path=row['receipt']['path'];bound(row['receipt']);r=read(path)
        assert r['accounting']['active_processes']==0 and not r['changed']
        files.add(path);stem=(ROOT/path).stem
        for suffix in ('.json','_dependencies.json'):files.add(P+stem+suffix)
        work=ROOT/E/(stem+'.work')
        for p in work.rglob('*'):
            q=p.relative_to(ROOT).as_posix()
            if p.is_file() and q in fresh:files.add(q)
        for snap in read(E+stem+'.work/start.json')['snapshots']:
            q=(ROOT/snap['stored']).relative_to(ROOT).as_posix()
            if q in fresh:files.add(q)
    for q in fresh:
        if q.startswith(E+'carrand_fit_region_143_noise_chain_v2/'):files.add(q)
        if q.startswith(E+'carrand_northern_growth_chain_v2/'):
            name=q.rsplit('/',1)[-1]
            if name.startswith(('HOLD_','ACK_','RELEASE_')) or (name.startswith('STEP_') and int(name.split('_')[1])<=30):files.add(q)
    dest=E+'carrand_region143_preparation_delivery_v1.json';files.add(dest)
    parsed=0
    for path in sorted(files-{dest}):
        p=ROOT/path;assert p.is_file(),path
        assert p.suffix.lower() not in ('.npy','.npz','.bin','.png','.jpg'),path
        if p.suffix=='.py':ast.parse(p.read_text(encoding='utf-8-sig'),filename=path);parsed+=1
        if p.suffix=='.json':read(path)
    save(dest,dict(passed=True,written_utc=datetime.now(timezone.utc).isoformat(),contract=ref(P+'carrand_system_contract_v90.json'),
        progress=new['region143_preparation_progress_v90'],preservation=new['data_retention']['audit'],assets_reverified=pres['summary']['asset_count'],
        historical_contract_fields_unchanged=len(old.keys()-changed),active_chain_sources_unchanged=True,python_files_parsed=parsed,
        stable_northern_step=30,files_to_stage=sorted(files),scope='Stable completed and failed jobs, immutable source/config snapshots and v90 audit. Numerical arrays remain managed outside Git. Later northern outputs excluded. No full terrain or hydrology completion.'))
    print(json.dumps(dict(passed=True,files=len(files),python_files_parsed=parsed,assets=pres['summary']['asset_count'])))


if __name__=='__main__':main()
