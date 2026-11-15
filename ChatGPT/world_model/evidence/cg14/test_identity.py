"""Reuse the existing pre/post complete-source snapshot and local attestation."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[3]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,data):
    with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(data,f,indent=2);f.write('\n')
git=lambda *args:subprocess.check_output(['git',*args],cwd=R).decode('utf-8')
scope=['ChatGPT/world_model','v3_new_world/modeling/scripts',':(exclude)ChatGPT/world_model/evidence/**',':(exclude)ChatGPT/world_model/attestations/**',':(exclude,glob)ChatGPT/world_model/**/*.md']
files=lambda:sorted(set(git('ls-files','-z','--cached','--others','--exclude-standard','--',*scope).strip('\0').split('\0')))
snapshot=D/'TEST_INPUTS.json';mode=sys.argv[1]
stamp=lambda:datetime.now(timezone.utc).isoformat()
if mode=='capture':
    paths=files();assert paths and all((R/rel).is_file() for rel in paths)
    assert 'ChatGPT/world_model/tests/fixtures/morphology_failure_20261114.json' in paths
    save(snapshot,dict(schema='local-test-inputs-v1',written_utc=stamp(),tested_revision=None,
        source_base_revision=git('rev-parse','HEAD').strip(),source_committed_before_run=False,pathspecs=scope,
        tested_worktree_changes=git('diff','--name-only','HEAD','--',*scope).splitlines(),
        files=[dict(path=rel,bytes=(R/rel).stat().st_size,sha256=sha(R/rel)) for rel in paths]))
    print(json.dumps(dict(input_files=len(paths),snapshot_sha256=sha(snapshot))))
else:
    inputs=read(snapshot);paths=files()
    assert paths==[v['path'] for v in inputs['files']], 'Changed complete input file set'
    for row in inputs['files']:assert sha(R/row['path'])==row['sha256'],row['path']
    print(json.dumps(dict(input_files=len(paths),all_hashes_match=True,file_set_unchanged=True)))
    if mode=='attest':
        report_path=D/'checks_r1/out/TESTS.json';report=read(report_path)
        owner_path=D/'checks_r1_owner.result.json';owner=read(owner_path)
        start_path=D/'checks_r1_owner.start.json';start=read(start_path)
        assert report['passed'] and report['suite']=='all' and not any(report[k] for k in ('failures','errors','skipped'))
        assert report['dependency_preflight_passed'] and owner['exit_code']==0 and owner['accounting']['active_processes']==0
        for row in report['test_sources']:assert sha(R/'ChatGPT/world_model'/row['path'])==row['sha256']
        manifest=read(D/'checks_r1/out/VALIDATOR.json')
        assert manifest['manifest_valid'] and not manifest['production_ready'] and not manifest['production_authorized']
        verification=read(D/'verify_r2/out/VERIFY.json');assert verification['passed'] and len(verification['retained_fields_match_prototype'])==22
        receipts=[snapshot,report_path,owner_path,start_path,D/'checks_r1/out/TEST_LOG.txt',D/'checks_r1/out/TEST_PROGRESS.txt',
                  D/'checks_r1/out/VALIDATOR.json',D/'verify_r2/out/VERIFY.json',D/'probe_r3/out/REPORT.json',D/'focused_r2/out/TESTS.json',
                  R/'ChatGPT/world_model/tools/run_contract_tests_v5.py',R/'ChatGPT/world_model/evidence/si14/run_checks_progress.py']
        att=dict(schema='local-test-attestation-v1',written_utc=stamp(),attested_by='Codex integrating session',
            tested_source_revision=None,source_base_revision=inputs['source_base_revision'],source_committed_before_run=False,
            source_identity_authority='Exact pre-run file hashes and complete file set, checked after testing and commit.',
            suite=report['suite'],passed=True,tests_run=report['tests_run'],failures=[],errors=[],skips=[],
            dependency_preflight_passed=True,required_dependencies=report['required_dependencies'],python=report['python'],
            platform=report['platform'],suite_seconds=report['seconds'],owner_seconds=owner['elapsed_seconds'],
            limits=start['limits'],test_sources=report['test_sources'],
            source_identity=dict(path=snapshot.relative_to(R).as_posix(),sha256=sha(snapshot),input_files=len(paths),complete_file_set_verified=True),
            files=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p),bytes=p.stat().st_size) for p in receipts],
            full_suite_rerun=True,hosted_ci_used=False,production_acceptance=False,scientific_acceptance=False,
            new_layouts=0,new_terrain_attempts=0,
            limits_of_claim='Generic ceiling-guided component routing under the original error box, controls, physical limits and morphology ranges. Exact represented-drop correction fixes the reproduced float64-geometry failure. All 22 integrated fields match the prototype; three of four morphology ranges still fail. No real attempt, layout, acquisition, full-size release or novelty certification.')
        save(R/'ChatGPT/world_model/attestations/20261114_cg14_local.json',att)
    else:assert mode=='check'
