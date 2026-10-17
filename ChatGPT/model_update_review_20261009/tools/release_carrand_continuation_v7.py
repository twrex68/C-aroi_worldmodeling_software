"""Release the held v7 queue after v6's host reboot at northern step102."""
import datetime
import subprocess

from prepare_carrand_region143_context_v3 import ROOT, P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from carrand_process_identity_v2 import process_identity


CHAIN = E + 'carrand_continuation_chain_v7/'


def git(*args):
    return subprocess.run(['git', *args], cwd=ROOT, check=True,
                          capture_output=True).stdout


def paths(raw):
    return {part.decode('utf-8') for part in raw.split(b'\0') if part}


def main():
    launch_ref = ref(E + 'carrand_continuation_chain_v7_launch.json')
    launch = read(launch_ref['path'])
    state = process_identity(launch['controller_pid'])
    assert state['live'] and state['creation_filetime'] == launch['creation_filetime']
    start_ref = ref(CHAIN + 'START.json')
    start = read(start_ref['path'])
    plan_ref = ref(P + 'carrand_continuation_plan_v7.json')
    plan = read(plan_ref['path'])
    assert start['controller_pid'] == state['pid']
    assert start['plan'] == plan_ref and launch['plan'] == plan_ref
    assert start['total_remaining_jobs'] == plan['remaining_jobs'] == 497
    first = plan['large_blocks'][0]
    assert first['region'] == 'northern' and first['first_step'] == first['last_step'] == 102
    assert first['parent_stem'] == 'carrand_northern_segment_101_v2'
    assert first['stem_pattern'] == 'carrand_northern_segment_%03d_v3'
    assert start['prior_launch'] == plan['prior_launch']
    assert start['prior_last_result'] == plan['prior_last_result']
    assert start['interrupted_start'] == plan['interrupted_start']
    assert not (ROOT / CHAIN / 'RUN_RELEASE.json').exists()
    assert not list((ROOT / CHAIN).glob('JOB_*'))
    assert not (ROOT / CHAIN / 'STOPPED.json').exists()

    catalogue_ref = ref(E + 'carrand_data_preservation_v100.json')
    catalogue = read(catalogue_ref['path'])
    assert catalogue_ref == plan['preservation']
    assert catalogue['passed'] and not catalogue['failures']
    previous = read(E + 'carrand_data_preservation_v99.json')
    assert catalogue['summary']['prior_assets_checked'] == len(previous['assets'])
    assert catalogue['previous_catalogue'] == ref(E + 'carrand_data_preservation_v99.json')
    assert not (ROOT / E / 'carrand_continuation_chain_v6/STOPPED.json').exists()
    assert not (ROOT / E / 'carrand_continuation_chain_v6/COMPLETE.json').exists()
    terminal, terminal_ref = passed('carrand_northern_segment_101_v2')
    assert plan['terminal_northern_step101'] == dict(
        receipt=terminal_ref, control=terminal['result']['control'])
    assert plan['prior_last_result'] == ref(E + 'carrand_continuation_chain_v6/JOB_0005_RESULT.json')
    assert plan['interrupted_start'] == ref(E + 'carrand_continuation_chain_v6/JOB_0006_START.json')
    assert plan['incident'] == ref(E + 'carrand_v6_step102_reboot_v1.json')
    assert not (ROOT / E / 'carrand_northern_segment_102_v2.json').exists()
    assert not (ROOT / E / 'carrand_northern_segment_102_v3.json').exists()
    assert not (ROOT / E / 'carrand_northern_segment_102_v3.work').exists()

    assert git('branch', '--show-current').decode().strip() == 'codex/carrand-input-inventory-20261010'
    assert not paths(git('diff', '--cached', '--name-only', '-z'))
    milestone = git('rev-parse', 'HEAD').decode().strip()
    for path in (T + 'release_carrand_continuation_v7.py',
                 T + 'run_carrand_continuation_chain_v7.py',
                 T + 'launch_carrand_continuation_chain_v7.py',
                 T + 'prepare_carrand_v7_recovery_v1.py',
                 T + 'prepare_carrand_northern_segment_v3.py',
                 P + 'carrand_continuation_plan_v7.json',
                 E + 'carrand_data_preservation_v100.json',
                 E + 'carrand_v6_step102_reboot_v1.json',
                 E + 'carrand_continuation_chain_v7_launch.json',
                 CHAIN + 'START.json'):
        assert git('show', 'HEAD:' + path) == (ROOT / path).read_bytes(), path
    release = CHAIN + 'RUN_RELEASE.json'
    save(release, dict(controller_pid=launch['controller_pid'],
        creation_filetime=launch['creation_filetime'], start=start_ref,
        released_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        preservation=catalogue_ref, committed_milestone=milestone,
        next_region='northern', next_step=102, completed_northern_steps=101,
        completed_numerical_steps_replayed=False,
        interrupted_step102_attempt_retained=True,
        reason='V6 host rebooted after five passing jobs. Step102 has only an uncompleted seed journal in its retained v2 work directory. Catalogue100 verified saved assets. Continue the unchanged serial numerical recipe in a fresh v3 step102 work directory without replaying steps through101.'))
    git('add', '--', release)
    assert paths(git('diff', '--cached', '--name-only', '-z')) == {release}
    git('-c', 'core.whitespace=cr-at-eol', 'diff', '--cached', '--check')
    git('commit', '-q', '-m', 'Release Carrand controller v7 at northern step102')
    print(dict(release=ref(release),
               commit=git('rev-parse', 'HEAD').decode().strip()))


if __name__ == '__main__':
    main()
