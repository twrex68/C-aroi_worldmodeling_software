"""Bind the full owned v5 run to the working source and recheck saved evidence."""
import argparse
import subprocess
from pathlib import Path
from world_model.harness import native_release as b
from world_model.harness.ticket_budget import QUEUE
from world_model.safe_io import write_new_json

HERE, ROOT = b.DIRECTORY, b.REPO
EV = 'ChatGPT/world_model/evidence/'
SCOPE = ['ChatGPT/world_model','v3_new_world/modeling/scripts',
         ':(exclude)ChatGPT/world_model/evidence/**',':(exclude)ChatGPT/world_model/attestations/**',
         ':(exclude,glob)ChatGPT/world_model/**/*.md',':(exclude)ChatGPT/world_model/harness/QUEUE.json',
         ':(exclude)ChatGPT/world_model/harness/DASHBOARD.html', ':(exclude)ChatGPT/world_model/harness/QUEUE.lock']
EVIDENCE = [f':(glob){EV}**/{name}' for name in ('run_job.ps1','OBLIGATIONS.json','CONTROL.json')]


def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT).decode('utf8')


def identities():
    files = set()
    for scope in (SCOPE,EVIDENCE):
        files.update(git('ls-files','-z','--cached','--others','--exclude-standard','--',*scope).split('\0'))
    files.discard('')
    files.discard(EV+'t001b04/CONTROL.json')
    files.update(b.read(ROOT/(EV+'ha04/TEST_INPUTS_R3.json'))['verification_dependencies'])
    files.update(b.read(HERE/'INPUTS_r2.json')['files'])
    files.update(str(p.relative_to(ROOT).as_posix()) for p in (
        HERE/'attest.py',HERE/'verify_r1/out/READBACK.json',HERE/'INPUTS_r2.json',
        b.MODEL/'evidence/t001s04/checkpoint/CHECKPOINT.json'))
    return {name:b.digest(ROOT/name) for name in sorted(files)}


def run(mode, job):
    before = HERE/(job+'_INPUTS.json')
    if mode == 'capture':
        raw = identities()
        write_new_json(before,dict(base_revision=git('rev-parse','HEAD').strip(),tested_source_revision=None,
            files=raw,scope=SCOPE,evidence_scope=EVIDENCE,
            queue_before=b.read(QUEUE),control_before=b.read(HERE/'CONTROL.json')))
        print(len(raw),'source and evidence identities captured')
        return
    snapshot = b.read(before)
    if snapshot['files'] != identities():
        raise ValueError('Pre/post source identities or membership differ')
    report_path = HERE/job/'out/TESTS.json'
    report = b.read(report_path)
    owner = b.read(HERE/(job+'_owner.result.json'))
    tested = {('ChatGPT/world_model/'+row['path']):row['sha256'] for row in report['test_sources']}
    expected = {p:v for p,v in snapshot['files'].items()
                if Path(p).parent.as_posix()=='ChatGPT/world_model/tests' and Path(p).name.startswith('test_') and p.endswith('.py')}
    assert tested == expected
    assert (report['passed'] and report['suite']=='all' and report['tests_run']>0 and report['dependency_preflight_passed']
            and report['failures']==report['errors']==report['skipped']==[] and report['output'].rstrip().endswith('OK'))
    assert owner['state']=='WORKER_EXITED' and owner['exit_code']==owner['accounting']['active_processes']==0
    start = b.read(HERE/(job+'_owner.start.json'))
    cmd = b.command_for(job)
    assert start['command']==cmd[cmd.index('--')+1:] and b.digest(HERE/(job+'_source.py'))==b.digest(b.WORKERS['tests'])
    q0, q1 = snapshot['queue_before'], b.read(QUEUE)
    for q in (q0,q1):
        ticket = next(t for t in q['tickets'] if t['id']==b.TICKET)
        if q is q1:
            settled = ticket['job_receipts'].pop(b.ROUND+'/'+job)
            assert settled['state']=='settled' and settled['elapsed_seconds']==owner['elapsed_seconds']
            ticket['used']['jobs']-=1
            ticket['used']['owner_seconds']-=settled['elapsed_seconds']
        ticket['used']['owner_seconds']=round(ticket['used']['owner_seconds'],8)
    assert q0==q1
    control = b.read(HERE/'CONTROL.json')
    last = control['jobs'].pop()
    assert last['id']==job and control==snapshot['control_before']
    files = [report_path,before,HERE/'CONTROL.json',HERE/'run_job.ps1',HERE/'software.json',
             HERE/(job+'_source.py'),b.MODEL/'tools/run_contract_tests_v5.py',
             *(HERE/(job+s) for s in ('_owner.start.json','_owner.result.json','_owner.obligations.json','_precheck.obligations.json'))]
    attestation = b.MODEL/'attestations/20261204_lp_t001b_local.json'
    write_new_json(attestation,dict(schema='local-test-attestation-v1',ticket=b.TICKET,
        tested_source_revision=None,base_revision=snapshot['base_revision'],source_identity=before.relative_to(ROOT).as_posix(),
        working_source_identities_verified=len(snapshot['files']),discovered_test_modules_verified=len(tested),
        files={p.relative_to(ROOT).as_posix():b.digest(p) for p in files},limits=start['limits'],
        owner_seconds=owner['elapsed_seconds'],full_suite_rerun=True,production_acceptance=False,
        log='Complete unittest log in the report output field',
        **{key:report[key] for key in ('platform','python','suite','tests_run','failures','errors','skipped',
                                      'required_dependencies','dependency_preflight_passed')}))
    parsed=b.read(attestation)
    assert all(b.digest(ROOT/k)==v for k,v in parsed['files'].items())
    print(report['tests_run'],'passed; all source and report identities rechecked')


if __name__ == '__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('mode', choices=['capture','verify'])
    ap.add_argument('job')
    args=ap.parse_args()
    run(args.mode,args.job)
