"""Complete-source snapshot and local-test attestation for nf15 (modes: capture, check, attest).

REUSE CHECK: same scope pathspecs, snapshot schema and attestation schema as cg14/test_identity.py
(local-test-attestation-v1). The suite itself is the unchanged v5 runner through
si14/run_checks_progress.py in one owned worker. Differences from cg14, stated: the source was
committed before this run, so the tested revision is recorded, and the snapshot still hashes the
complete file set including untracked inputs.
"""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[3];JOB='tests_r23'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,data):
    with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(data,f,indent=2);f.write('\n')
git=lambda *args:subprocess.check_output(['git',*args],cwd=R).decode('utf-8')
scope=['ChatGPT/world_model','v3_new_world/modeling/scripts',':(exclude)ChatGPT/world_model/evidence/**',':(exclude)ChatGPT/world_model/attestations/**',':(exclude,glob)ChatGPT/world_model/**/*.md']
files=lambda:sorted(set(git('ls-files','-z','--cached','--others','--exclude-standard','--',*scope).strip('\0').split('\0')))
snapshot=D/'TEST_INPUTS.json';mode=sys.argv[1];stamp=lambda:datetime.now(timezone.utc).isoformat()
if mode=='capture':
    paths=files();assert paths and all((R/rel).is_file() for rel in paths)
    for rel in ('ChatGPT/world_model/network_first.py','ChatGPT/world_model/tests/test_network_first_producer.py','v3_new_world/modeling/scripts/l3_plains_stage_v148.py'):assert rel in paths,rel
    changed=git('diff','--name-only','HEAD','--',*scope).splitlines();assert changed==[],changed
    untracked=sorted(set(git('ls-files','-z','--others','--exclude-standard','--',*scope).strip('\0').split('\0'))-{''})
    save(snapshot,dict(schema='local-test-inputs-v1',written_utc=stamp(),tested_revision=git('rev-parse','HEAD').strip(),
        source_base_revision=git('rev-parse','HEAD').strip(),source_committed_before_run=True,pathspecs=scope,
        tested_worktree_changes=changed,untracked_inputs_in_scope=untracked,
        files=[dict(path=rel,bytes=(R/rel).stat().st_size,sha256=sha(R/rel)) for rel in paths]))
    print(json.dumps(dict(input_files=len(paths),untracked=untracked,snapshot_sha256=sha(snapshot))))
else:
    inputs=read(snapshot);paths=files()
    assert paths==[v['path'] for v in inputs['files']],'Changed complete input file set'
    for row in inputs['files']:assert sha(R/row['path'])==row['sha256'],row['path']
    assert git('diff','--name-only',inputs['tested_revision'],'--',*scope).splitlines()==[],'Scope differs from the tested revision'
    print(json.dumps(dict(input_files=len(paths),all_hashes_match=True,file_set_unchanged=True)))
    if mode=='attest':
        report_path=D/JOB/'out/TESTS.json';report=read(report_path)
        owner_path=D/(JOB+'_owner.result.json');owner=read(owner_path);start_path=D/(JOB+'_owner.start.json');start=read(start_path)
        assert report['passed'] and report['suite']=='all' and not any(report[k] for k in ('failures','errors','skipped'))
        assert report['dependency_preflight_passed'] and owner['exit_code']==0 and owner['accounting']['active_processes']==0
        for row in report['test_sources']:assert sha(R/'ChatGPT/world_model'/row['path'])==row['sha256']
        manifest=read(D/JOB/'out/VALIDATOR.json');assert manifest['manifest_valid'] and not manifest['production_ready'] and not manifest['production_authorized']
        integration=read(D/'probe_r14/out/REPORT.json');assert integration['passed'] and all(v['equals_probe_r13'] for v in integration['results'].values())
        for key,rel in (('producer_sha256','v3_new_world/modeling/scripts/l3_plains_stage_v148.py'),('module_sha256','ChatGPT/world_model/network_first.py'),('adapter_sha256','ChatGPT/world_model/district_carver.py')):
            assert integration[key]==sha(R/rel),rel                                     # the fixture check ran on exactly the attested code
        verification=read(D/'verify_r6/out/VERIFY.json');assert verification['passed']
        receipts=[snapshot,report_path,owner_path,start_path,D/JOB/'out/TEST_LOG.txt',D/JOB/'out/TEST_PROGRESS.txt',D/JOB/'out/VALIDATOR.json',
                  D/'probe_r14/out/REPORT.json',D/'probe_r13/out/REPORT.json',D/'verify_r6/out/VERIFY.json',
                  R/'ChatGPT/world_model/tools/run_contract_tests_v5.py',R/'ChatGPT/world_model/evidence/si14/run_checks_progress.py']
        save(R/'ChatGPT/world_model/attestations/20261115_nf15_local.json',dict(schema='local-test-attestation-v1',written_utc=stamp(),
            attested_by='Claude, primary code writer from 15 November 2026 (author decision D-5)',
            tested_source_revision=inputs['tested_revision'],source_base_revision=inputs['source_base_revision'],source_committed_before_run=True,
            source_identity_authority='Committed revision with no worktree change in scope, plus exact pre-run hashes of the complete file set including untracked inputs, rechecked after testing.',
            suite=report['suite'],passed=True,tests_run=report['tests_run'],failures=[],errors=[],skips=[],
            dependency_preflight_passed=True,required_dependencies=report['required_dependencies'],python=report['python'],
            platform=report['platform'],suite_seconds=report['seconds'],owner_seconds=owner['elapsed_seconds'],
            limits=start['limits'],test_sources=report['test_sources'],
            source_identity=dict(path=snapshot.relative_to(R).as_posix(),sha256=sha(snapshot),input_files=len(paths),complete_file_set_verified=True,
                untracked_inputs_in_scope=inputs['untracked_inputs_in_scope']),
            files=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p),bytes=p.stat().st_size) for p in receipts],
            earlier_unattested_runs='tests_r2, tests_r20, tests_r21 and tests_r22 ran the suite by plain unittest discovery on earlier states of this work; they are retained as evidence and are not this attestation.',
            full_suite_rerun=True,hosted_ci_used=False,production_acceptance=False,scientific_acceptance=False,new_layouts=0,new_terrain_attempts=0,
            limits_of_claim='Network-first plains constructor as an opt-in manufactured-component route (producer v148, adapter method network_first). Every earlier route is unchanged. On the frozen analytical fixture the route reproduces independently verified heights on four seeds and meets the four morphology ranges. The coarse base must be near level. No real-frame terrain, real attempt, review layout, acquisition, full-size release, novelty certification or terrain acceptance.'))
    else:assert mode=='check'
