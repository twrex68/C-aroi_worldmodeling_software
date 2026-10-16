"""Commit this bounded milestone and release only its acknowledged checkpoint."""
import argparse
import datetime
import json
import subprocess
from prepare_carrand_region143_context_v3 import ROOT, E, P, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held, snapshot


def git(*args):
    return subprocess.run(['git', *args], cwd=ROOT, check=True, capture_output=True).stdout


def paths(raw):
    return {v.decode('utf-8') for v in raw.split(b'\0') if v}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', choices=('commit', 'release', 'observe'))
    a = ap.parse_args()
    chain = E+'carrand_continuation_chain_v3/'
    if a.mode == 'observe':
        result = snapshot()
        starts = sorted((ROOT/chain).glob('JOB_*_START.json'))
        result['latest_job_start'] = read(starts[-1].relative_to(ROOT).as_posix())
        result['release'] = ref(chain+'RELEASE_texture_working_growth_v1.json')
        print(json.dumps(result))
        return
    identity = held('texture_working_growth_v1')
    delivery, delivery_ref = passed('carrand_texture_growth_delivery_v1')
    assert delivery['accounting']['active_processes'] == 0
    assert git('branch', '--show-current').decode().strip() == 'codex/carrand-input-inventory-20261010'
    assert not paths(git('diff', '--cached', '--name-only', '-z'))
    if a.mode == 'commit':
        inventory = read(E+'carrand_texture_growth_delivery_v1_inventory.json')
        for row in inventory['files']:
            assert ref(row['path']) == row, row['path']
        candidates = paths(git('ls-files', '--others', '--exclude-standard', '-z')) | paths(git('diff', '--name-only', '-z'))
        docs = {'ChatGPT/world_model/'+n for n in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md',
                'CARRAND_RELIEF_METHOD.md','RUN_CONTROL.md','SARAL_INTEGRATION_AUDIT_2026-10-11.md')}
        forensic = {r['identity']['path'] for r in read(E+'carrand_controller_interruption_v2.json')['zero_filled_files']}
        selected = {p for p in candidates if (p.startswith((T, P, E)) or p in docs)
                    and p not in forensic and not p.endswith(('_stdout.log', '_stderr.log'))}
        assert docs <= selected and E+'carrand_completion_estimate_20261016_v3.json' in selected
        ordered = sorted(selected)
        for start in range(0, len(ordered), 40):
            git('add', '--', *ordered[start:start+40])
        assert paths(git('diff', '--cached', '--name-only', '-z')) == selected
        git('-c', 'core.whitespace=cr-at-eol', 'diff', '--cached', '--check')
        output = git('commit', '-q', '-m', 'Complete Carrand additional600-step growth and verify native returns')
        print(json.dumps(dict(commit=git('rev-parse','HEAD').decode().strip(), files=len(selected), output=output.decode())))
    else:
        milestone = git('rev-parse', 'HEAD').decode().strip()
        for path in (E+'carrand_texture_growth_delivery_v1.json', P+'carrand_system_contract_v116.json',
                     T+'commit_carrand_texture_growth_v1.py'):
            assert git('show', 'HEAD:'+path) == (ROOT/path).read_bytes(), path
        ack = read(chain+'ACK_texture_working_growth_v1.json')
        assert ack['next_task']['region'] == 121 and ack['next_task']['step'] == 167
        release = chain+'RELEASE_texture_working_growth_v1.json'
        save(release, dict(controller_pid=identity['controller_pid'], creation_filetime=identity['creation_filetime'],
            released_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
            hold=ref(chain+'HOLD_texture_working_growth_v1.json'), ack=ref(chain+'ACK_texture_working_growth_v1.json'),
            bounded_delivery=delivery_ref, committed_milestone=milestone, next_region=121, next_step=167,
            reason='All59 additional regions completed full600-step growth and independently verified native returns;122 smaller regions are complete. '
                   'Catalogue64 verifies every retained asset and original input, including708 production checkpoints, the independent pilot and59 native returns. Final metadata passed. '
                   'Resume the unchanged larger-region queue; no terrain or hydrology completion is implied.'))
        git('add', '--', release)
        assert paths(git('diff', '--cached', '--name-only', '-z')) == {release}
        git('-c', 'core.whitespace=cr-at-eol', 'diff', '--cached', '--check')
        git('commit', '-q', '-m', 'Resume Carrand large growth at step167 after additional-region completion')
        print(json.dumps(dict(release=ref(release), commit=git('rev-parse','HEAD').decode().strip())))


if __name__ == '__main__':
    main()
