"""Prepare retained-array audit after exact v7 queue completion.

Run only after v7 COMPLETE and the matching controller has exited. This
prepares one bounded serial catalogue job; it does not start a native return.
"""
import datetime
import subprocess

from prepare_carrand_region143_context_v3 import ROOT, P, E, T, read, ref
from carrand_durable_metadata_v1 import save
from carrand_process_identity_v2 import process_identity
from launch_carrand_scoped_worker_v5 import validate_policy


CHAIN = E + 'carrand_continuation_chain_v7/'
STEM = 'carrand_v7_terminal_preservation_v101'


def main():
    launch_ref = ref(E + 'carrand_continuation_chain_v7_launch.json')
    launch = read(launch_ref['path'])
    assert launch['schema'] == 'carrand-controller-launch-v7'
    assert launch['controller_pid'] == 22436
    assert launch['creation_filetime'] == 134367248914068530
    identity = process_identity(launch['controller_pid'])
    assert not (identity['present'] and identity['creation_filetime'] == launch['creation_filetime']
                and identity['live']), identity
    assert not (ROOT / CHAIN / 'STOPPED.json').exists()
    complete_ref = ref(CHAIN + 'COMPLETE.json')
    complete = read(complete_ref['path'])
    assert complete['passed'] and complete['completed_jobs'] == 497
    assert complete['all_requested_raw_growth_complete']
    assert not complete['native_returns_complete'] and not complete['whole_fits_complete']
    final_ref = ref(CHAIN + 'JOB_0497_RESULT.json')
    final = read(final_ref['path'])
    assert final['passed'] and final['task']['region'] == 12
    assert final['task']['step'] == final['task']['total'] == 300
    assert ref(final['receipt']['path']) == final['receipt']
    assert ref(final['control']['path']) == final['control']
    assert read(final['receipt']['path'])['passed']
    assert read(final['control']['path'])['passed']
    prior_ref = ref(E + 'carrand_data_preservation_v100.json')
    prior = read(prior_ref['path'])
    assert prior['passed'] and not prior['failures']
    assert not (ROOT / E / 'carrand_data_preservation_v101.json').exists()

    raw = subprocess.run(['git', 'ls-files', '--others', '--exclude-standard', '-z'],
                         cwd=ROOT, check=True, capture_output=True).stdout
    paths = {part.decode('utf-8') for part in raw.split(b'\0') if part}
    paths = {path for path in paths if path.startswith((T, P, E))
             and path.endswith('.json')}
    paths.update('ChatGPT/world_model/' + name for name in (
        'README.md', 'HANDOFF_CARRAND_PILOT.md', 'CARRAND_INPUT_CONTRACT.md',
        'CARRAND_RELIEF_METHOD.md', 'RUN_CONTROL.md',
        'SARAL_INTEGRATION_AUDIT_2026-10-11.md'))
    paths.update((CHAIN + 'COMPLETE.json', CHAIN + 'JOB_0497_RESULT.json'))
    forensic = read(E + 'carrand_controller_interruption_v2.json')
    paths.update(row['identity']['path'] for row in forensic['zero_filled_files'])
    inventory_path = E + STEM + '_inventory.json'
    save(inventory_path, dict(schema='carrand-v7-terminal-preservation-inventory-v101',
        written_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        files=[ref(path) for path in sorted(paths)], count=len(paths),
        exited_controller=identity, queue_completion=complete_ref,
        scope='Saved producer-bound metadata at the exact completed v7 queue, before terminal native returns.'))

    cfg = read(P + 'carrand_whole_fit_plan_v3_preservation_v1.json')
    deps = read(cfg['inputs']['provenance_dependencies']['path'])
    sources = {row['path']: row for row in deps['sources']}
    for name in ('audit_carrand_preservation_bounded_v3',
                 'prepare_carrand_v7_terminal_preservation_v101',
                 'run_carrand_terminal_preservation_v101',
                 'run_carrand_terminal_returns_and_assembly_v6',
                 'prepare_carrand_terminal_large_return_v5',
                 'assemble_carrand_fit_raw_support_v1',
                 'verify_carrand_fit_raw_support_v1',
                 'prepare_carrand_fit_raw_support_v1'):
        suffix = '.ps1' if name.startswith('run_') else '.py'
        sources[T + name + suffix] = ref(T + name + suffix)
    deps['sources'] = [sources[key] for key in sorted(sources)]
    deps_path = P + STEM + '_dependencies.json'
    save(deps_path, deps)
    cfg['worker_module'] = 'audit_carrand_preservation_bounded_v3'
    cfg['worker_source'] = ref(T + cfg['worker_module'] + '.py')
    cfg['catalogue_version'] = 101
    cfg['inputs'] = dict(runtime_probe=cfg['inputs']['runtime_probe'],
        provenance_dependencies=ref(deps_path), preservation=prior_ref,
        metadata_inventory=ref(inventory_path), terminal_growth=final['control'],
        controller_start=ref(CHAIN + 'START.json'), controller_launch=launch_ref,
        controller_complete=complete_ref, final_result=final_ref,
        source_plan=ref(E + 'carrand_whole_fit_source_plan_v3.json'),
        current_contract=ref(P + 'carrand_system_contract_v144.json'),
        interruption=ref(E + 'carrand_controller_interruption_v2.json'),
        v5_stop=ref(E + 'carrand_continuation_chain_v5/STOPPED.json'),
        v5_fault=ref(E + 'carrand_v5_step97_profile_fault_v1.json'),
        v6_reboot=ref(E + 'carrand_v6_step102_reboot_v1.json'))
    cfg['execution']['phase'] = 'policy-check'
    cfg['execution']['prerequisites'] = [
        dict(stage='complete_v7_raw_growth', receipt=final['receipt'],
             control=final['control'])]
    profile_path = P + STEM + '.json'
    validate_policy(cfg)
    save(profile_path, cfg)
    print(dict(profile=profile_path, metadata_files=len(paths), catalogue=101))


if __name__ == '__main__':
    main()
