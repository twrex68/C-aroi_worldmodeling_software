"""Release the exact v5 Region143 step86 queue after local preservation."""
import datetime
import json
import subprocess

from prepare_carrand_region143_context_v3 import ROOT, P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from carrand_process_identity_v2 import process_identity


CHAIN = E + 'carrand_continuation_chain_v5/'


def git(*args):
    return subprocess.run(['git', *args], cwd=ROOT, check=True,
                          capture_output=True).stdout


def paths(raw):
    return {value.decode('utf-8') for value in raw.split(b'\0') if value}


def main():
    launch_ref = ref(E + 'carrand_continuation_chain_v5_launch.json')
    launch = read(launch_ref['path'])
    state = process_identity(launch['controller_pid'])
    assert state['live'] and state['creation_filetime'] == launch['creation_filetime']
    start_ref = ref(CHAIN + 'START.json')
    start = read(start_ref['path'])
    plan_ref = ref(P + 'carrand_continuation_plan_v5.json')
    plan = read(plan_ref['path'])
    assert start['controller_pid'] == state['pid']
    assert start['plan'] == plan_ref and launch['plan'] == plan_ref
    assert start['total_remaining_jobs'] == plan['remaining_jobs'] == 1082
    first = plan['large_blocks'][0]
    assert first['region'] == 143 and first['first_step'] == 86
    assert first['parent_stem'] == 'carrand_fit_region_143_segment_085_v2'
    assert start['prior_stop'] == plan['prior_stop']
    assert start['prior_last_result'] == plan['prior_last_result']
    assert not (ROOT / CHAIN / 'RUN_RELEASE.json').exists()
    assert not list((ROOT / CHAIN).glob('JOB_*'))
    assert not (ROOT / CHAIN / 'STOPPED.json').exists()

    receipt, receipt_ref = passed('carrand_controller_repair_preservation_v2')
    catalogue = read(receipt['result']['control']['path'])
    assert catalogue['passed'] and not catalogue['failures']
    assert catalogue['summary']['prior_assets_checked'] == 12031
    assert catalogue['summary']['asset_count'] == 12087
    assert ref(E + 'carrand_data_preservation_v93.json')['sha256'] == receipt['result']['control']['sha256']
    prior_stop = read(E + 'carrand_continuation_chain_v4/STOPPED.json')
    assert prior_stop['completed_jobs'] == 28
    assert prior_stop['attempted_task']['step'] == 86
    assert read(E + 'carrand_continuation_chain_v4/RELEASE_whole_fit_source_plan_v2.json') is None
    terminal, terminal_ref = passed('carrand_fit_region_143_segment_085_v2')
    assert plan['terminal_143_step85'] == dict(receipt=terminal_ref,
                                               control=terminal['result']['control'])
    assert plan['prior_last_result'] == ref(E + 'carrand_continuation_chain_v4/JOB_0028_RESULT.json')

    assert git('branch', '--show-current').decode().strip() == 'codex/carrand-input-inventory-20261010'
    assert not paths(git('diff', '--cached', '--name-only', '-z'))
    milestone = git('rev-parse', 'HEAD').decode().strip()
    for path in (T + 'release_carrand_continuation_v5.py',
                 T + 'run_carrand_continuation_chain_v5.py',
                 P + 'carrand_continuation_plan_v5.json',
                 E + 'carrand_data_preservation_v93.json',
                 E + 'carrand_continuation_chain_v5_launch.json',
                 CHAIN + 'START.json'):
        assert git('show', 'HEAD:' + path) == (ROOT / path).read_bytes(), path
    release = CHAIN + 'RUN_RELEASE.json'
    save(release, dict(controller_pid=launch['controller_pid'],
        creation_filetime=launch['creation_filetime'], start=start_ref,
        released_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        bounded_integrity_receipt=receipt_ref, committed_milestone=milestone,
        next_region=143, next_step=86, completed_region143_steps=85,
        completed_numerical_steps_replayed=False,
        reason='Catalogue93 verifies all prior and current saved assets. V4 rejected a malformed hold release before step86; its28 passed jobs remain retained. Resume the unchanged serial queue from Region143 step86 under policyv4.'))
    git('add', '--', release)
    assert paths(git('diff', '--cached', '--name-only', '-z')) == {release}
    git('-c', 'core.whitespace=cr-at-eol', 'diff', '--cached', '--check')
    git('commit', '-q', '-m', 'Release Carrand controller v5 at Region143 step86')
    print(json.dumps(dict(release=ref(release),
                          commit=git('rev-parse', 'HEAD').decode().strip())))


if __name__ == '__main__':
    main()
