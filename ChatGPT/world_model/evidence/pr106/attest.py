"""Attest the local software suite and publication inputs for PR 106."""
import hashlib,json,subprocess,sys
from pathlib import Path

here=Path(__file__).resolve().parent
model=here.parents[1]
root=model.parents[1]
ev='ChatGPT/world_model/evidence/'
job=sys.argv[2]
before=here/(job+'_INPUTS.json')
att=model/'attestations'/('20261217_pr106_'+job+'.json')
def git(*args):
    return subprocess.check_output(['git',*args],cwd=root).decode().strip()
def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))
def save(path,value):
    with path.open('x',encoding='utf8',newline='\n') as f:
        json.dump(value,f,indent=2)
        f.write('\n')
def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def rel(p):return p.relative_to(root).as_posix()
def identities():
    paths=set()
    for spec in (['ChatGPT/world_model','v3_new_world/modeling/scripts',
                  ':(exclude)'+ev+'**',':(exclude)ChatGPT/world_model/attestations/**',
                  ':(exclude,glob)ChatGPT/world_model/**/*.md'],
                 [f':(glob){ev}**/{name}' for name in ('CONTROL.json','run_job.ps1','OBLIGATIONS.json')]):
        paths.update(git('ls-files','-z','--cached','--others','--exclude-standard','--',*spec).split('\0'))
    paths.discard('')
    paths.add(ev+'c00911/verify_r1_source.py')
    paths.add(rel(model/'production_research/critical_review_20261212/CODEX_HANDOFF.txt'))
    paths.discard(rel(here/'CONTROL.json'))
    paths.update(read(model/'evidence/ha04/TEST_INPUTS_R3.json')['verification_dependencies'])
    paths.update(rel(here/name) for name in ['worker.py','attest.py'])
    return {name:digest(root/name) for name in sorted(paths)}
if sys.argv[1]=='capture':
    files=identities()
    save(before,dict(base_revision=git('rev-parse','HEAD'),files=files,
         control_before=read(here/'CONTROL.json'),expected='Full v5, dependency preflight, no failures, errors or skips, unchanged inputs, closed owner.'))
    print(len(files),'input identities')
    sys.exit()
snapshot=read(before)
after=identities()
if snapshot['files']!=after:
    print([k for k in set(snapshot['files'])|set(after) if snapshot['files'].get(k)!=after.get(k)][:15])
    raise ValueError('changed source or input membership')
report=here/job/'out/TESTS.json'
r=read(report)
tested={'ChatGPT/world_model/'+s['path']:s['sha256'] for s in r['test_sources']}
expected={rel(p):digest(p) for p in (model/'tests').glob('test_*.py')}
assert tested==expected
owner=read(here/(job+'_owner.result.json'))
start=read(here/(job+'_owner.start.json'))
assert r['suite']=='all' and r['tests_run'] and r['passed'] and r['dependency_preflight_passed']
assert r['errors']==r['failures']==r['skipped']==[] and r['output'].rstrip().endswith('OK')
assert owner['state']=='WORKER_EXITED' and owner['exit_code']==owner['accounting']['active_processes']==0
assert digest(here/'worker.py')==digest(here/(job+'_source.py'))
assert all(read(here/(job+'_'+s+'.obligations.json'))['allowed'] for s in ('owner','precheck'))
files=[before,report,model/'tools/run_contract_tests_v5.py',here/'attest.py',here/'worker.py',here/'run_job.ps1',here/'OBLIGATIONS.json',here/'CONTROL.json']
files.extend(here/(job+s) for s in ('_source.py','_owner.start.json','_owner.result.json','_owner.obligations.json','_precheck.obligations.json'))
if sys.argv[1]=='verify':
    save(att,dict(schema='local-test-attestation-v1',ticket='PR-106',
         base_revision=snapshot['base_revision'],tested_source_revision=snapshot['base_revision'],source_identity=rel(before),
         working_source_identities_verified=len(after),discovered_test_modules_verified=len(tested),
         files={rel(p):digest(p) for p in files},limits=start['limits'],owner_seconds=owner['elapsed_seconds'],
         full_suite_rerun=True,production_acceptance=False,log='Complete unittest log in the report output field',
         **{k:r[k] for k in ('platform','python','suite','tests_run','failures','errors','skipped','required_dependencies','dependency_preflight_passed')}))
assert all(digest(root/k)==v for k,v in read(att)['files'].items())
print(r['tests_run'],'passed;',len(tested),'test files;',len(after),'verified inputs')
