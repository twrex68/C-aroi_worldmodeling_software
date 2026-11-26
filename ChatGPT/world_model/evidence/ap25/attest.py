"""Bind the committed S0 source and the gated v5 suite to the local attestation."""
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROUND = Path(__file__).resolve().parent
ROOT = ROUND.parents[3]
MODEL = ROOT / 'ChatGPT/world_model'
SNAPSHOT = ROUND / 'TEST_INPUTS.json'
ATTESTATION = MODEL / 'attestations/20261125_s0_local.json'
EV = 'ChatGPT/world_model/evidence/'
WORKER = EV + 'mp22/suite.py'
SCOPE = ['ChatGPT/world_model', 'v3_new_world/modeling/scripts',
         ':(exclude)ChatGPT/world_model/evidence/**', ':(exclude)ChatGPT/world_model/attestations/**',
         ':(exclude,glob)ChatGPT/world_model/**/*.md']
EXTRA = [WORKER, EV + 'ap25/attest.py', EV + 'ap25/OBLIGATIONS.json',
         ':(glob)' + EV + '**/*.ps1', ':(glob)' + EV + '**/*.cmd', ':(glob)' + EV + '**/*.bat',
         ':(glob)' + EV + '**/*.sh', ':(glob)' + EV + '**/CONTROL.json',
         ':(glob)' + EV + '**/OBLIGATIONS.json', EV + 'LP_R04_20261025/downstream_fit_floor_20261030_r5.contract.json',
         ':(glob)' + EV + 'LP_R04_20261025/receiving_join*/READBACK.json',
         EV + 'LP_R04_20261025/receiving_join_chain_proof_20261109/FIT.json',
         ':(glob)' + EV + 'receiving_join_chain_recovery_20261109_owner*.result.json']


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT).decode('utf-8')


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def identity(path):
    return dict(path=path.relative_to(ROOT).as_posix(), bytes=path.stat().st_size, sha256=digest(path))


def save(path, data):
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(data, stream, indent=1, ensure_ascii=False)
        stream.write('\n')


def read(path):
    return json.loads(path.read_bytes())


def snapshot():
    names = set()
    for scope in (SCOPE, EXTRA):
        names.update(git('ls-files', '-z', '--cached', '--others', '--exclude-standard', '--', *scope).split('\0'))
    names.discard('')
    # This control gets one job registration between capture and the suite. Check it explicitly below.
    names.remove(EV + 'ap25/CONTROL.json')
    return [identity(ROOT / name) for name in sorted(names)]


def verify_inputs():
    recorded = read(SNAPSHOT)
    if snapshot() != recorded['files']:
        raise ValueError('Input membership or bytes changed from the pre-run snapshot')
    if git('diff', '--name-only', recorded['tested_revision'], '--', *SCOPE).strip():
        raise ValueError('Tracked software inputs differ from the tested revision')
    return recorded


def main(mode):
    if mode == 'capture':
        for scope in (SCOPE, EXTRA):
            assert not git('status', '--porcelain', '--untracked-files=all', '--', *scope).strip()
        assert read(ROUND / 'CONTROL.json')['jobs'] == []
        files = snapshot()
        save(SNAPSHOT, dict(schema='local-test-inputs-v1', tested_revision=git('rev-parse', 'HEAD').strip(),
                            source_committed_before_run=True, pathspecs=SCOPE, evidence_pathspecs=EXTRA,
                            untracked_inputs_in_scope=[], files=files))
        print(f'Captured {len(files)} input identities')
        return
    inputs = verify_inputs()
    jobs = read(ROUND / 'CONTROL.json')['jobs']
    assert len(jobs) == 1 and jobs[0]['worker'] == WORKER and jobs[0]['sha256'] == digest(ROOT / WORKER)
    job = jobs[0]['id']
    start, result, gate = [ROUND / (job + '_owner.' + suffix + '.json') for suffix in ('start', 'result', 'obligations')]
    test = ROUND / job / 'out/TESTS.json'
    suite, owner, launch = read(test), read(result), read(start)
    assert suite['suite'] == 'all' and suite['passed'] and suite['tests_run'] >= 542
    assert not (suite['failures'] or suite['errors'] or suite['skipped']) and suite['dependency_preflight_passed']
    assert owner['state'] == 'WORKER_EXITED' and owner['exit_code'] == 0 and owner['accounting']['active_processes'] == 0
    assert read(gate)['allowed'] is True and read(gate)['declaration'] == read(ROUND / 'OBLIGATIONS.json')
    assert Path(launch['command'][2]).resolve() == ROOT / WORKER
    assert {row['path'] for row in suite['test_sources']} == {p.relative_to(MODEL).as_posix() for p in (MODEL/'tests').glob('test_*.py')}
    assert all(digest(MODEL / row['path']) == row['sha256'] for row in suite['test_sources'])
    receipts = [SNAPSHOT, test, start, result, gate, ROUND/'CONTROL.json', ROUND/'OBLIGATIONS.json',
                ROOT/WORKER, MODEL/'tools/run_contract_tests_v5.py', MODEL/'owned_process_v4.py']
    if mode == 'verify':
        att = read(ATTESTATION)
        assert att['tested_source_revision'] == inputs['tested_revision'] and att['files'] == [identity(p) for p in receipts]
        print(f"Verified {len(inputs['files'])} inputs, {len(receipts)} receipts, {suite['tests_run']} tests")
        return
    if mode != 'attest':
        raise ValueError(mode)
    save(ATTESTATION, dict(schema='local-test-attestation-v1', written_utc=datetime.now(timezone.utc).isoformat(),
        attested_by='Codex, D-105', tested_source_revision=inputs['tested_revision'], source_base_revision=inputs['tested_revision'],
        source_committed_before_run=True, source_identity=identity(SNAPSHOT), input_files=len(inputs['files']),
        suite='all', passed=True, tests_run=suite['tests_run'], failures=[], errors=[], skips=[],
        python=suite['python'], platform=suite['platform'], dependency_preflight_passed=True,
        required_dependencies=suite['required_dependencies'], suite_seconds=suite['seconds'], owner_seconds=owner['elapsed_seconds'],
        limits=launch['limits'], test_sources=suite['test_sources'], files=[identity(p) for p in receipts],
        full_suite_rerun=True, hosted_ci_used=False, production_acceptance=False, scientific_acceptance=False,
        new_layouts=0, new_terrain_attempts=0, limits_of_claim='Software and evidence guardrails at the recorded revision. '
        'The complete unittest log is the output field in TESTS.json. No geographic ruling test or terrain acceptance is inferred.'))


if __name__ == '__main__':
    main(sys.argv[1])
