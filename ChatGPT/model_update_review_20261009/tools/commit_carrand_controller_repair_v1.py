"""Commit verified v3 terminal recovery, then release the exact v4 gate."""
import argparse
import datetime
import json
import subprocess

from prepare_carrand_region143_context_v3 import ROOT, E, P, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from carrand_process_identity_v2 import process_identity


CHAIN = E + 'carrand_continuation_chain_v4/'
DOCS = {'ChatGPT/world_model/' + name for name in (
    'README.md', 'HANDOFF_CARRAND_PILOT.md', 'CARRAND_INPUT_CONTRACT.md',
    'CARRAND_RELIEF_METHOD.md', 'RUN_CONTROL.md',
    'SARAL_INTEGRATION_AUDIT_2026-10-11.md')}


def git(*args):
    return subprocess.run(['git', *args], cwd=ROOT, check=True,
                          capture_output=True).stdout


def paths(raw):
    return {value.decode('utf-8') for value in raw.split(b'\0') if value}


def gate():
    launch = read(E + 'carrand_continuation_chain_v4_launch.json')
    state = process_identity(launch['controller_pid'])
    assert state['live'] and state['creation_filetime'] == launch['creation_filetime']
    assert read(CHAIN + 'START.json')['controller_pid'] == state['pid']
    assert not (ROOT / CHAIN / 'RUN_RELEASE.json').exists()
    assert not list((ROOT / CHAIN).glob('JOB_*'))
    receipt, receipt_ref = passed('carrand_controller_repair_preservation_v1')
    cat = read(receipt['result']['control']['path'])
    assert cat['passed'] and not cat['failures']
    assert cat['summary']['prior_assets_checked'] == 11853
    assert ref(E + 'carrand_data_preservation_v92.json')['sha256'] == receipt['result']['control']['sha256']
    contract = read(P + 'carrand_system_contract_v144.json')
    assert contract['controller_repair_v144']['terminal_121']['receipt'] == ref(
        E + 'carrand_fit_region_121_segment_600_v1.json')
    assert contract['controller_repair_v144']['plan'] == ref(P + 'carrand_continuation_plan_v4.json')
    return launch, receipt_ref


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', choices=('commit', 'release'))
    mode = ap.parse_args().mode
    launch, preservation_ref = gate()
    assert git('branch', '--show-current').decode().strip() == 'codex/carrand-input-inventory-20261010'
    assert not paths(git('diff', '--cached', '--name-only', '-z'))
    if mode == 'commit':
        candidates = (paths(git('ls-files', '--others', '--exclude-standard', '-z'))
                      | paths(git('diff', '--name-only', '-z')))
        forensic = {row['identity']['path'] for row in read(
            E + 'carrand_controller_interruption_v2.json')['zero_filled_files']}
        selected = {path for path in candidates
                    if (path.startswith((T, P, E)) or path in DOCS)
                    and path not in forensic
                    and not path.endswith(('_stdout.log', '_stderr.log'))}
        assert DOCS <= selected
        assert P + 'carrand_system_contract_v144.json' in selected
        assert E + 'carrand_data_preservation_v92.json' in selected
        assert P + 'carrand_continuation_plan_v4.json' in selected
        ordered = sorted(selected)
        for offset in range(0, len(ordered), 40):
            git('add', '--', *ordered[offset:offset + 40])
        assert paths(git('diff', '--cached', '--name-only', '-z')) == selected
        git('-c', 'core.whitespace=cr-at-eol', 'diff', '--cached', '--check')
        git('commit', '-q', '-m', 'Preserve Carrand Region121 terminal and v4 recovery gate')
        print(json.dumps(dict(commit=git('rev-parse', 'HEAD').decode().strip(),
                              files=len(selected))))
        return
    milestone = git('rev-parse', 'HEAD').decode().strip()
    for path in (P + 'carrand_system_contract_v144.json',
                 P + 'carrand_continuation_plan_v4.json',
                 E + 'carrand_data_preservation_v92.json',
                 E + 'carrand_continuation_chain_v4_launch.json',
                 T + 'commit_carrand_controller_repair_v1.py'):
        assert git('show', 'HEAD:' + path) == (ROOT / path).read_bytes(), path
    release = CHAIN + 'RUN_RELEASE.json'
    save(release, dict(controller_pid=launch['controller_pid'],
                       creation_filetime=launch['creation_filetime'],
                       start=ref(CHAIN + 'START.json'),
                       released_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                       bounded_integrity_receipt=preservation_ref,
                       committed_milestone=milestone,
                       next_region=143, next_step=58,
                       completed_region121_steps=600,
                       completed_numerical_steps_replayed=False,
                       reason='Catalogue92 verifies prior and new saved assets. '
                              'Region121 step600 passed; v3 stopped only on a terminal '
                              'metadata-key mismatch. Continue the exact remaining queue '
                              'from Region143 step58 under unchanged policyv4.'))
    git('add', '--', release)
    assert paths(git('diff', '--cached', '--name-only', '-z')) == {release}
    git('-c', 'core.whitespace=cr-at-eol', 'diff', '--cached', '--check')
    git('commit', '-q', '-m', 'Release Carrand controller v4 at Region143 step58')
    print(json.dumps(dict(release=ref(release),
                          commit=git('rev-parse', 'HEAD').decode().strip())))


if __name__ == '__main__':
    main()
