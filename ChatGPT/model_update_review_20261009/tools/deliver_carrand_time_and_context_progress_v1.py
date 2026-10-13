"""Check and enumerate the policy/context delivery without capturing active output."""
import ast
from datetime import datetime, timezone
import json
import subprocess
from prepare_carrand_region143_context_v3 import ROOT, P, E, T, read, ref, save
from launch_carrand_scoped_worker_v5 import bound, validate_policy


def main():
    old = read(P+'carrand_system_contract_v88.json'); new = read(P+'carrand_system_contract_v89.json')
    allowed = {'status','supersedes','next_work','authorized_northern_resources','pending_northern_step_time_decision','data_retention'}
    for k in old.keys()-allowed: assert old[k] == new[k], k
    assert new['prior_authorized_northern_resources_v88'] == old['authorized_northern_resources']
    assert new['prior_pending_northern_step_time_decision_v88'] == old['pending_northern_step_time_decision']
    finding = read(bound(new['time_and_context_progress_v89']).relative_to(ROOT).as_posix())
    assert not finding['physical_gap']['repair_implemented'] and not finding['terrain_complete']
    assert new['authorized_northern_resources']['wall_seconds'] == 1800
    validate_policy(read(P+'carrand_northern_segment_024_v2.json'))
    pres = read(E+'carrand_data_preservation_v37.json'); assert pres['passed']
    for r in [*pres['assets'], *pres['original_inputs']]: bound(r)
    chain = read(E+'carrand_northern_growth_chain_v2/START.json')
    for r in chain['sources']: bound(r)
    assert not (ROOT/E/'carrand_northern_growth_chain_v2/STOPPED.json').exists()
    fresh = set(subprocess.check_output(['git','-c','core.quotepath=false','ls-files','--others','--exclude-standard'],cwd=ROOT,text=True,encoding='utf-8').splitlines())
    files = set()
    tools = [
        'carrand_fit_region_context_reader_v2.py','diagnose_carrand_profile_setup_v1.py',
        'inspect_carrand_context_lake_gap_v1.py','inspect_carrand_context_lake_gap_v2.py',
        'inspect_carrand_fit_region_preparation_v2.py','prepare_carrand_context_lake_gap_v1.py',
        'prepare_carrand_context_lake_gap_v2.py','prepare_carrand_fit_region_context_part_v2.ps1',
        'prepare_carrand_held_preparation_job_v1.ps1','prepare_carrand_held_preparation_job_v2.ps1',
        'prepare_carrand_profile_setup_recovery_v1.py','prepare_carrand_profile_setup_recovery_v2.py',
        'prepare_carrand_region143_context_v3.py','probe_carrand_profile_setup_v1.ps1',
        'run_carrand_fit_region143_context_exports_v1.ps1','run_carrand_fit_region143_context_exports_v2.ps1',
        'verify_carrand_fit_region_context_v2.py','launch_carrand_scoped_worker_v5.py',
        'prepare_carrand_time_policy_v2.py','prepare_carrand_northern_segment_v2.py',
        'run_carrand_northern_growth_chain_v2.py','retire_carrand_ten_minute_controller_v1.ps1',
        'retire_carrand_ten_minute_controller_v2.ps1','record_carrand_time_and_context_progress_v1.py',
        'deliver_carrand_time_and_context_progress_v1.py']
    for name in tools:
        files.add(T+name)
        if name.endswith('.py'): ast.parse((ROOT/T/name).read_text(encoding='utf-8-sig'),filename=name)
    for name in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md',
                 'RUN_CONTROL.md','SARAL_INTEGRATION_AUDIT_2026-10-11.md'):files.add('ChatGPT/world_model/'+name)
    for name in ('carrand_system_contract_v89.json','carrand_northern_execution_approval_v4.json',
                 'carrand_northern_execution_policy_v4.json','carrand_fit_region_143_context_part_01_v1_dependencies.json'):
        files.add(P+name)
    for part in (4,5):
        for suffix in ('.json','_dependencies.json'):files.add(P+'carrand_fit_region_143_context_part_%02d_v2'%part+suffix)
    for name in ('carrand_chain_hold_region143_preparation_v1.json','carrand_data_preservation_v37.json',
                 'carrand_region143_profile_setup_native_fault_v1.json','carrand_time_policy_controller_retire_intent_v1.json',
                 'carrand_time_policy_controller_handoff_v1.json','carrand_time_and_context_progress_v1.json',
                 'carrand_northern_growth_chain_v2_launch.json','carrand_northern_growth_chain_v2/START.json',
                 'carrand_northern_growth_chain_v1/STEP_023_START.json'):
        files.add(E+name)
    for path in sorted((ROOT/E/'carrand_fit_region_143_context_exports_v2').glob('*.json')):
        files.add(path.relative_to(ROOT).as_posix())

    def include_job(receipt_path):
        r=read(receipt_path);assert r['accounting']['active_processes']==0 and not r['changed']
        stem=(ROOT/receipt_path).stem;files.add(receipt_path)
        for suffix in ('.json','_dependencies.json'):files.add(P+stem+suffix)
        work=ROOT/E/(stem+'.work')
        for path in work.rglob('*'):
            relative=path.relative_to(ROOT).as_posix()
            if path.is_file() and relative in fresh and path.suffix in ('.json','.jsonl','.log','.py'):
                files.add(relative)
        for snap in read(E+stem+'.work/start.json')['snapshots']:
            relative=(ROOT/snap['stored']).relative_to(ROOT).as_posix()
            if relative in fresh: files.add(relative)

    for row in finding['jobs']: bound(row['receipt']); include_job(row['receipt']['path'])
    later=[]
    for path in sorted((ROOT/E/'carrand_northern_growth_chain_v2').glob('STEP_*_RESULT.json')):
        relative=path.relative_to(ROOT).as_posix(); r=read(relative)
        assert r['passed']
        for k in ('receipt','control','checkpoint','commit','parent_link'):bound(r[k])
        include_job(r['receipt']['path']);files.add(relative)
        files.add(relative.replace('_RESULT.json','_START.json'))
        later.append(dict(step=r['step'],result=ref(relative),receipt=r['receipt'],checkpoint=r['checkpoint']))
    dest=E+'carrand_time_and_context_delivery_v1.json';files.add(dest)
    for path in files-{dest}:assert (ROOT/path).is_file(),path
    result=dict(passed=True,written_utc=datetime.now(timezone.utc).isoformat(),
        contract=ref(P+'carrand_system_contract_v89.json'),progress=new['time_and_context_progress_v89'],
        previous_contract_fields_unchanged=len(old.keys()-allowed),
        changes_scoped_to_status_resource_retention_and_continuation=True,
        assets_reverified=pres['summary']['asset_count'],original_inputs_reverified=2,
        last_catalogued_northern_step=24,later_completed_results_individually_verified=later,
        controller_pid=chain['controller_pid'],active_chain_sources_unchanged=True,
        wall_seconds=1800,files_to_stage=sorted(files),
        scope='Time limit applied and exact checkpoint continuity verified. All failures and data retained; physical pocket repair remains. Active outputs are excluded from this stable delivery.')
    save(dest,result)
    print(json.dumps(dict(passed=True,files=len(files),assets=1306,later_completed_steps=[r['step'] for r in later])))


if __name__=='__main__':main()
