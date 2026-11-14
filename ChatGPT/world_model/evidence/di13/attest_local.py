"""Bind the fresh full local pass to pre/post source identities and receipts."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,subprocess
D=Path(__file__).resolve().parent;R=D.parents[3]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
snap=read(D/'TEST_INPUTS_BEFORE.json');tests=read(D/'checks_r1/out/TESTS.json')
assert tests['passed'] and tests['tests_run']==395 and tests['skipped']==tests['failures']==tests['errors']==[] and tests['dependency_preflight_passed']
assert all(x['available'] for x in tests['required_dependencies'])
for f in snap['files']:assert sha(R/f['path'])==f['sha256'],f['path']
paths=set(subprocess.check_output(['git','ls-files','-z','--cached','--others','--exclude-standard','--',*snap['pathspecs']],cwd=R).decode().strip('\0').split('\0'))
assert paths=={f['path'] for f in snap['files']}
assert not subprocess.check_output(['git','diff','--name-only',snap['tested_revision'],'--',*snap['pathspecs']],cwd=R).strip()
for f in tests['test_sources']:assert sha(R/'ChatGPT/world_model'/f['path'])==f['sha256']
assert {f['path'] for f in tests['test_sources']}=={p.relative_to(R/'ChatGPT/world_model').as_posix() for p in (R/'ChatGPT/world_model/tests').glob('test_*.py')}
start=read(D/'checks_r1_owner.start.json');owner=read(D/'checks_r1_owner.result.json')
assert owner['state']=='WORKER_EXITED' and owner['exit_code']==0 and owner['accounting']['active_processes']==0
assert datetime.fromisoformat(snap['written_utc'])<datetime.fromisoformat(start['written_utc'])
paths=[D/'TEST_INPUTS_BEFORE.json',D/'checks_r1/out/TESTS.json',D/'checks_r1/out/TEST_LOG.txt',D/'checks_r1/out/VALIDATOR.json',D/'checks_r1_owner.start.json',D/'checks_r1_owner.result.json',D/'verify_r1/out/VERIFY.json',D/'SCIENTIFIC_REVIEW.json',R/'ChatGPT/world_model/evidence/nq13/run_checks.py',R/'ChatGPT/world_model/tools/run_contract_tests_v5.py']
out=dict(schema='local-test-attestation-v1',written_utc=datetime.now(timezone.utc).isoformat(),attested_by='Codex integrating session',
    tested_source_revision=snap['tested_revision'],suite=tests['suite'],passed=True,tests_run=395,failures=0,errors=0,skips=[],
    dependency_preflight_passed=True,required_dependencies=tests['required_dependencies'],python=tests['python'],platform=tests['platform'],
    suite_seconds=tests['seconds'],owner_seconds=owner['elapsed_seconds'],limits=start['limits'],run_started_utc=start['written_utc'],run_closed_utc=owner['written_utc'],
    files=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p),bytes=p.stat().st_size) for p in paths],test_sources=tests['test_sources'],
    source_identity=dict(snapshot_captured_before_run=True,all_recorded_input_hashes_match_after_run=True,input_files=len(snap['files']),file_set_unchanged=True,pathspecs=snap['pathspecs']),
    full_suite_rerun=True,hosted_ci_used=False,production_acceptance=False,scientific_source_admission=False,
    limits_of_claim=['Actual Windows working-checkout pass; no fresh Linux or hermetic clean-checkout result claimed.',
        'New source-analysis workers are checked by separate full-population and saved-array verifiers, not by the contract suite.',
        'The full suite preceded later imagery/evidence workers; their independent verification is separate. Production/test/dependency scope remains identical.',
        'Later publication metadata must leave the declared source scope unchanged.'])
p=R/'ChatGPT/world_model/attestations/20261113_di13_local.json';assert not p.exists();p.write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(passed=True,tests=395,skips=0,input_files=len(snap['files']),sha256=sha(p))))

