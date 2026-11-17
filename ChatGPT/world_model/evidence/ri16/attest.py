"""Complete-source snapshot and local-test attestation for ri16 (modes: capture, check, attest).

REUSE CHECK: nf15/attest.py with the round, job, required files and receipts changed; same scope
pathspecs, snapshot schema and attestation schema (local-test-attestation-v1). The suite is the
unchanged v5 runner through si14/run_checks_progress.py in one owned worker, on committed source.
"""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[3];JOB='tests_r5'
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
    for rel in ('ChatGPT/world_model/network_first.py','ChatGPT/world_model/district_carver.py','ChatGPT/world_model/tests/test_network_first_producer.py',
                'v3_new_world/modeling/scripts/l3_plains_stage_v150.py','v3_new_world/modeling/scripts/l3_plains_stage_v151.py'):assert rel in paths,rel
    changed=git('diff','--name-only','HEAD','--',*scope).splitlines();assert changed==[],changed
    untracked=sorted(set(git('ls-files','-z','--others','--exclude-standard','--',*scope).strip('\0').split('\0'))-{''})
    save(snapshot,dict(schema='local-test-inputs-v1',written_utc=stamp(),tested_revision=git('rev-parse','HEAD').strip(),
        source_base_revision=git('rev-parse','HEAD').strip(),source_committed_before_run=True,pathspecs=scope,
        tested_worktree_changes=changed,untracked_inputs_in_scope=untracked,
        files=[dict(path=rel,bytes=(R/rel).stat().st_size,sha256=sha(R/rel)) for rel in paths]))
    print(json.dumps(dict(input_files=len(paths),untracked=len(untracked),snapshot_sha256=sha(snapshot))))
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
        fixture=read(D/'probe_r10/out/REPORT.json');sizes=read(D/'probe_r9/out/REPORT.json');real=read(D/'verify_r3/out/VERIFY.json')
        assert fixture['passed'] and sizes['passed'] and real['passed'] and real['checks']['complete_drainage']
        receipts=[snapshot,report_path,owner_path,start_path,D/JOB/'out/TEST_LOG.txt',D/JOB/'out/TEST_PROGRESS.txt',D/JOB/'out/VALIDATOR.json',
                  D/'probe_r10/out/REPORT.json',D/'probe_r9/out/REPORT.json',D/'probe_r7/out/REPORT.json',D/'verify_r3/out/VERIFY.json',D/'candidate_r2/out/REPORT.json',
                  R/'ChatGPT/world_model/tools/run_contract_tests_v5.py',R/'ChatGPT/world_model/evidence/si14/run_checks_progress.py']
        save(R/'ChatGPT/world_model/attestations/20261116_ri16_local.json',dict(schema='local-test-attestation-v1',written_utc=stamp(),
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
            earlier_unattested_runs='tests_r1 to tests_r4 ran the suite by plain unittest discovery on earlier states of this work; they are retained as evidence and are not this attestation.',
            full_suite_rerun=True,hosted_ci_used=False,production_acceptance=False,scientific_acceptance=False,new_layouts=1,new_terrain_attempts=2,
            limits_of_claim='Network-first plains forms in producers v149 to v151, adapter method network_first_form and real-unit schema v3. Every earlier route is unchanged. Real attempt 21 was refused before terrain; real attempt 22 drains the whole inland frame with exact controls and is held on 1 km relief. The level-channel form of v151 passes analytical planes at three sizes and the frozen fixture on four seeds and has not run on the real frame. The fixture and plane reports cited here were produced before the v151 producer file existed, through direct constructor calls with the same settings; the tests prove the v151 route equals such a call bit for bit. No terrain acceptance, novelty certification or full-size release.'))
    else:assert mode=='check'
