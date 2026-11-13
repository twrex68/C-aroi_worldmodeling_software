"""Administrative index of an existing local pass; no new tests are claimed."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,subprocess
D=Path(__file__).resolve().parent;R=D.parents[3]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def git(*args):
    return subprocess.check_output(['git',*args],cwd=R,text=True,encoding='utf-8').strip()
base='a597ae3eba2b587d6503bbc7cd09a6a1e62e25bf';head=git('rev-parse','HEAD')
scope=['ChatGPT/world_model','v3_new_world/modeling/scripts',':(exclude)ChatGPT/world_model/evidence/**',
       ':(exclude)ChatGPT/world_model/attestations/**',':(exclude,glob)ChatGPT/world_model/**/*.md']
changed=git('diff','--name-only',base,'--',*scope).splitlines();assert not changed,changed
untracked=git('ls-files','--others','--exclude-standard','--',*scope).splitlines()
report=R/'ChatGPT/world_model/evidence/cn13/checks_r1/out/TESTS.json';tests=read(report)
assert tests['passed'] and tests['suite']=='all' and tests['tests_run']==395
assert tests['failures']==tests['errors']==tests['skipped']==[] and tests['dependency_preflight_passed']
assert all(x['available'] for x in tests['required_dependencies'])
for item in tests['test_sources']:assert sha(R/'ChatGPT/world_model'/item['path'])==item['sha256']
assert sorted(x['path'] for x in tests['test_sources'])==sorted(p.relative_to(R/'ChatGPT/world_model').as_posix() for p in (R/'ChatGPT/world_model/tests').glob('test_*.py'))
owner=R/'ChatGPT/world_model/evidence/cn13/checks_r1_owner.result.json';o=read(owner)
assert o['state']=='WORKER_EXITED' and o['exit_code']==0 and o['accounting']['active_processes']==0
start=R/'ChatGPT/world_model/evidence/cn13/checks_r1_owner.start.json';s=read(start)
assert s['limits']['wall_seconds']==300 and s['limits']['cpu_count']==4 and s['limits']['memory_bytes']==4294967296
started=datetime.fromisoformat(s['written_utc']).timestamp()
assert all((R/p).stat().st_mtime<started for p in untracked), 'Untracked input modified after test start'
inventory=D/'RETAINED_UNTRACKED_INPUTS.json';assert not inventory.exists()
inventory.write_text(json.dumps(dict(written_utc=datetime.now(timezone.utc).isoformat(),
    limitation='Retrospective current hashes, not hashes captured at test time. All recorded modification times predate the test; timestamps alone are not cryptographic proof of test-time identity. These retained files were not edited by the policy change.',
    files=[dict(path=p,bytes=(R/p).stat().st_size,sha256=sha(R/p),mtime_ns=(R/p).stat().st_mtime_ns) for p in untracked]),indent=2)+'\n',encoding='utf-8')
tree_paths=['ChatGPT/world_model/tests','ChatGPT/world_model/profiles','v3_new_world/modeling/scripts']
trees=[]
for path in tree_paths:
    b=git('rev-parse',base+':'+path);h=git('rev-parse',head+':'+path);assert b==h
    trees.append(dict(path=path,tested_tree_oid=b,verified_tree_oid=h))
refs=[report,owner,start,report.with_name('TEST_LOG.txt'),report.with_name('VALIDATOR.json'),
      R/'ChatGPT/world_model/tools/run_contract_tests_v5.py',R/'ChatGPT/world_model/evidence/nq13/run_checks.py',
      R/'ChatGPT/world_model/requirements-ci.txt',R/'ChatGPT/world_model/requirements-local.txt',inventory]
proof=dict(schema='local-test-attestation-v1',written_utc=datetime.now(timezone.utc).isoformat(),attested_by='Codex integrating session',
    tested_source_revision=base,verified_against_revision=head,verification_includes_current_tracked_worktree=True,
    suite=tests['suite'],passed=True,tests_run=395,failures=0,errors=0,skips=[],dependency_preflight_passed=True,
    python=tests['python'],platform=tests['platform'],suite_seconds=tests['seconds'],owner_seconds=o['elapsed_seconds'],
    run_started_utc=s['written_utc'],run_closed_utc=o['written_utc'],limits=s['limits'],
    files=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p),bytes=p.stat().st_size) for p in refs],
    test_sources=tests['test_sources'],source_identity=dict(method='Git diff against tested source revision plus test/report SHA-256 checks',
        pathspecs=scope,changed_tracked_inputs=changed,retained_untracked_count=len(untracked),
        untracked_identity_limitation='See RETAINED_UNTRACKED_INPUTS.json. This is a local working-checkout pass, not a clean-checkout reproducibility claim.',trees=trees),
    carry_forward=dict(reason='Only evidence, resource bookkeeping, documentation, attestation files and hosted-workflow removal changed after the tested source revision.',
        full_suite_rerun_for_policy_change=False,hosted_workflow_inspected_separately=True,new_linux_run_claimed=False,
        evidence_scripts_covered_by_contract_suite=False,
        separate_data_verification=['ChatGPT/world_model/evidence/cn13/verify_r1/out/VERIFY.json','ChatGPT/world_model/evidence/cn13/verify_east_r1/out/VERIFY.json']),
    production_acceptance=False,scientific_source_admission=False,
    invalidation='Any relevant runtime, test, dependency, fixture or configuration change requires a new local run and attestation. Recheck source identity at final publication.')
dest=R/'ChatGPT/world_model/attestations/20261113_cn13_local.json';assert not dest.exists()
dest.write_text(json.dumps(proof,indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(passed=True,tests=395,skips=0,source_inputs_unchanged=True,attestation_sha256=sha(dest),production_acceptance=False)))
