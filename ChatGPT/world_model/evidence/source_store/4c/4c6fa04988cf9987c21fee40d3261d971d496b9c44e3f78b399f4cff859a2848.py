"""Release the exact v5 task after verified complete unowned raw pre-fit context."""
import datetime
import json
import subprocess

from prepare_carrand_region143_context_v3 import ROOT, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from carrand_process_identity_v2 import process_identity


CHAIN = E + 'carrand_continuation_chain_v5/'
TAG = 'unowned_raw_context_v1'


def git(*args):
    return subprocess.run(['git', *args], cwd=ROOT, check=True,
                          capture_output=True).stdout


def paths(raw):
    return {item.decode('utf-8') for item in raw.split(b'\0') if item}


def main():
    launch = read(E + 'carrand_continuation_chain_v5_launch.json')
    identity = process_identity(launch['controller_pid'])
    assert identity['live'] and identity['creation_filetime'] == launch['creation_filetime']
    hold_ref = ref(CHAIN + 'HOLD_' + TAG + '.json')
    ack_ref = ref(CHAIN + 'ACK_' + TAG + '.json')
    ack = read(ack_ref['path'])
    assert ack['hold'] == hold_ref and ack['controller_pid'] == identity['pid']
    assert not ack['worker_active'] and not ack['numerical_job_interrupted']
    assert not (ROOT / CHAIN / 'STOPPED.json').exists()
    next_task = ack['next_task']
    assert next_task['kind'] == 'segment' and next_task['region'] == 143
    assert next_task['step'] == 139
    assert not (ROOT / E / (next_task['stem'] + '.json')).exists()
    assert not (ROOT / CHAIN / ('RELEASE_' + TAG + '.json')).exists()
    prior_receipt, _ = passed(next_task['parent_stem'])
    prior = read(prior_receipt['result']['control']['path'])
    assert prior['completed_steps'] == 138 and prior['initial_region'] == 143
    candidate, candidate_ref = passed('carrand_unowned_raw_context_candidate_v1')
    verified, verified_ref = passed('carrand_unowned_raw_context_verified_v1')
    result = read(candidate['result']['control']['path'])
    proof = read(verified['result']['control']['path'])
    assert result['passed'] and all(result['checks'].values())
    assert proof['passed'] and all(proof['checks'].values())
    assert proof['inputs']['candidate'] == candidate['result']['control']
    assert result['source_counts']['prepared_held'] + result['source_counts']['retained_raw'] + result['source_counts']['source_only_held'] == proof['cells'] == 5280702
    assert proof['unowned_raw_complete'] and not proof['full_raw_surface_complete']
    assert result['unowned_raw_complete'] and not result['whole_fits_complete']
    preservation, preservation_ref = passed('carrand_unowned_raw_context_preservation_v1')
    catalogue = read(preservation['result']['control']['path'])
    assert catalogue['passed'] and not catalogue['failures']
    assert catalogue['summary']['prior_assets_checked'] == 12176
    assert catalogue['summary']['asset_count'] > 12176
    assert ref(E + 'carrand_data_preservation_v97.json')['sha256'] == preservation['result']['control']['sha256']
    assert git('branch', '--show-current').decode().strip() == 'codex/carrand-input-inventory-20261010'
    assert not paths(git('diff', '--cached', '--name-only', '-z'))
    milestone = git('rev-parse', 'HEAD').decode().strip()
    for path in (T + 'release_carrand_unowned_raw_context_v1.py',
                 E + 'carrand_unowned_raw_context_candidate_v1.json',
                 E + 'carrand_unowned_raw_context_verified_v1.json',
                 E + 'carrand_data_preservation_v97.json',
                 CHAIN + 'HOLD_' + TAG + '.json',
                 CHAIN + 'ACK_' + TAG + '.json'):
        assert git('show', 'HEAD:' + path) == (ROOT / path).read_bytes(), path
    release = CHAIN + 'RELEASE_' + TAG + '.json'
    save(release, dict(controller_pid=identity['pid'],
        creation_filetime=identity['creation_filetime'],
        released_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        hold=hold_ref, ack=ack_ref, candidate_receipt=candidate_ref,
        verification_receipt=verified_ref, bounded_integrity_receipt=preservation_ref,
        committed_milestone=milestone, next_region=143, next_step=139,
        numerical_job_interrupted=False,
        reason='All5,280,702 required unowned pre-fit raw cells have independently verified, disjoint preserved values. Owned raw assembly and whole fits remain pending; resume the unchanged v5 queue at step139.'))
    git('add', '--', release)
    assert paths(git('diff', '--cached', '--name-only', '-z')) == {release}
    git('-c', 'core.whitespace=cr-at-eol', 'diff', '--cached', '--check')
    git('commit', '-q', '-m', 'Release Carrand v5 after unowned raw-context proof')
    print(json.dumps(dict(release=ref(release),
                          commit=git('rev-parse', 'HEAD').decode().strip())))


if __name__ == '__main__':
    main()


