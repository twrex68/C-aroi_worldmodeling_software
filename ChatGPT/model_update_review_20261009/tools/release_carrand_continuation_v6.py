"""Release the held v6 queue at the unpublished northern step-97 profile."""
import datetime
import subprocess

from prepare_carrand_region143_context_v3 import ROOT, P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from carrand_process_identity_v2 import process_identity


CHAIN = E + 'carrand_continuation_chain_v6/'


def git(*args):
    return subprocess.run(['git', *args], cwd=ROOT, check=True,
                          capture_output=True).stdout


def paths(raw):
    return {part.decode('utf-8') for part in raw.split(b'\0') if part}


def main():
    launch_ref = ref(E + 'carrand_continuation_chain_v6_launch.json')
    launch = read(launch_ref['path'])
    state = process_identity(launch['controller_pid'])
    assert state['live'] and state['creation_filetime'] == launch['creation_filetime']
    start_ref = ref(CHAIN + 'START.json')
    start = read(start_ref['path'])
    plan_ref = ref(P + 'carrand_continuation_plan_v6.json')
    plan = read(plan_ref['path'])
    assert start['controller_pid'] == state['pid']
    assert start['plan'] == plan_ref and launch['plan'] == plan_ref
    assert start['total_remaining_jobs'] == plan['remaining_jobs'] == 502
    first = plan['large_blocks'][0]
    assert first['region'] == 'northern' and first['first_step'] == 97
    assert first['parent_stem'] == 'carrand_northern_segment_096_v2'
    assert start['prior_stop'] == plan['prior_stop']
    assert start['prior_last_result'] == plan['prior_last_result']
    assert start['prebuilt_step97_profile'] == plan['prebuilt_step97_profile']
    assert not (ROOT / CHAIN / 'RUN_RELEASE.json').exists()
    assert not list((ROOT / CHAIN).glob('JOB_*'))
    assert not (ROOT / CHAIN / 'STOPPED.json').exists()

    catalogue_ref = ref(E + 'carrand_data_preservation_v99.json')
    catalogue = read(catalogue_ref['path'])
    assert catalogue_ref == plan['preservation']
    assert catalogue['passed'] and not catalogue['failures']
    previous = read(E + 'carrand_data_preservation_v98.json')
    assert catalogue['summary']['prior_assets_checked'] == len(previous['assets'])
    assert catalogue['previous_catalogue'] == ref(E + 'carrand_data_preservation_v98.json')
    stop = read(E + 'carrand_continuation_chain_v5/STOPPED.json')
    assert stop['completed_jobs'] == 580
    assert stop['attempted_task']['region'] == 'northern'
    assert stop['attempted_task']['step'] == 97
    terminal, terminal_ref = passed('carrand_northern_segment_096_v2')
    assert plan['terminal_northern_step96'] == dict(
        receipt=terminal_ref, control=terminal['result']['control'])
    assert plan['prior_last_result'] == ref(E + 'carrand_continuation_chain_v5/JOB_0580_RESULT.json')
    assert plan['prebuilt_step97_profile'] == ref(P + 'carrand_northern_segment_097_v2.json')
    assert plan['prebuilt_step97_dependencies'] == ref(P + 'carrand_northern_segment_097_v2_dependencies.json')
    assert not (ROOT / E / 'carrand_northern_segment_097_v2.json').exists()
    assert not (ROOT / E / 'carrand_northern_segment_097_v2.work').exists()

    assert git('branch', '--show-current').decode().strip() == 'codex/carrand-input-inventory-20261010'
    assert not paths(git('diff', '--cached', '--name-only', '-z'))
    milestone = git('rev-parse', 'HEAD').decode().strip()
    for path in (T + 'release_carrand_continuation_v6.py',
                 T + 'run_carrand_continuation_chain_v6.py',
                 T + 'launch_carrand_continuation_chain_v6.py',
                 T + 'prepare_carrand_v6_recovery_v1.py',
                 P + 'carrand_continuation_plan_v6.json',
                 E + 'carrand_data_preservation_v99.json',
                 E + 'carrand_v5_step97_profile_fault_v1.json',
                 E + 'carrand_continuation_chain_v6_launch.json',
                 CHAIN + 'START.json'):
        assert git('show', 'HEAD:' + path) == (ROOT / path).read_bytes(), path
    release = CHAIN + 'RUN_RELEASE.json'
    save(release, dict(controller_pid=launch['controller_pid'],
        creation_filetime=launch['creation_filetime'], start=start_ref,
        released_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        preservation=catalogue_ref, committed_milestone=milestone,
        next_region='northern', next_step=97, completed_northern_steps=96,
        completed_numerical_steps_replayed=False,
        prebuilt_profile_reused=True,
        reason='V5 stopped after a Python GC access violation in metadata construction. Its 580 passed jobs and complete unpublished step-97 profile are retained; catalogue99 and source-only profile checks passed. Resume the same serial numerical recipe at northern step97.'))
    git('add', '--', release)
    assert paths(git('diff', '--cached', '--name-only', '-z')) == {release}
    git('-c', 'core.whitespace=cr-at-eol', 'diff', '--cached', '--check')
    git('commit', '-q', '-m', 'Release Carrand controller v6 at northern step97')
    print(dict(release=ref(release),
               commit=git('rev-parse', 'HEAD').decode().strip()))


if __name__ == '__main__':
    main()
