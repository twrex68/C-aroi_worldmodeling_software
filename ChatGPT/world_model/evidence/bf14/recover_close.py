"""Resume the unchanged accounting tail after a mixed-line-ending README guard.

The original close and its partial CONTROL record remain unchanged. No scientific
job repeats. The checkpoint produced here is the final accounting authority.
"""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil,subprocess
D=Path(__file__).resolve().parent;R=D.parents[3];O=D/'checkpoint'
original=(D/'close_round.py').read_text(encoding='utf-8')
# Reuse only the side-effect-free established IO helper definitions.
helpers=original[original.index('read=lambda p:'):original.index("ctl=read(D/'CONTROL.json')")]
exec(compile(helpers,str(D/'close_round.py')+':io_helpers','exec'))
ctl=read(D/'CONTROL.json');assert ctl.get('closed_utc') and not O.exists()
ledger_path=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json'
retention_path=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before=[sha(ledger_path),sha(retention_path)]
assert before==[ctl['ledger_before_sha256'],ctl['retention_before_sha256']]
ledger,retention=read(ledger_path),read(retention_path)
production_plan=ledger['production_focused_plan_20261106']
allowance=production_plan['allowance_replacement_20261108'];balance=allowance['close_20261109']
assert len(ledger['owners'])==1154 and balance['owned_seconds_remaining']==6.03
assert balance['new_output_bytes_remaining']==584883756
attestation_path=R/'ChatGPT/world_model/attestations/20261114_bf14_local.json'
attestation=read(attestation_path)
assert attestation['passed'] and attestation['tests_run']==435 and not attestation['full_suite_rerun']
for row in attestation['files']:assert sha(R/row['path'])==row['sha256'],row['path']
inputs=read(D.parent/'pg14/TEST_INPUTS.json')
actual_files=sorted(set(subprocess.check_output(['git','ls-files','-z','--cached','--others','--exclude-standard','--',*inputs['pathspecs']],cwd=R).decode('utf-8').strip('\0').split('\0')))
assert actual_files==[v['path'] for v in inputs['files']]
for row in inputs['files']:assert sha(R/row['path'])==row['sha256'],row['path']
assert sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')==ctl['production_manifest_sha256']
owners=[]
for job in ctl['jobs']:
    result_path=D/(job['id']+'_owner.result.json');result=read(result_path)
    assert result['accounting']['active_processes']==0 and result['elapsed_seconds']<=600
    assert result['exit_code']==(1 if job['id']=='verify_r1' else 0)
    assert not any(v.get('result')==str(result_path) for v in ledger['owners'])
    assert sha(R/job['worker'])==job['sha256']
    owners.append(dict(result=str(result_path),seconds=result['elapsed_seconds'],state=result['state'],
        exit_code=result['exit_code'],active_processes=0,
        peak_memory_bytes=result['accounting']['reported_peak_job_memory_bytes'],
        source='codex_banding_failure_fixture_tests',authority='standing_short_test_20261114'))
assert len(owners)==6
owned=sum(v['seconds'] for v in owners);assert owned==ctl['owned_test_seconds_charged']
advisory=read(D/'ADVISORY_RECEIPT.json')['total_known_seconds']
administrative=2.3251092
ordinary_remaining=round(ctl['ordinary_non_test_seconds_start']-advisory-administrative,2)
assert ordinary_remaining==1.25
stamp=datetime.now(timezone.utc).isoformat();status=ctl['status']
next_work=('Trace the 127 initial request-floor topology interval conflicts on the frozen bf14 fixture. '
    'Distinguish proposal-specific obstruction from global infeasibility while preserving controls, physical bounds and original morphology ranges. '
    'Do not propose another real attempt until the failure fixture drains and passes those unchanged ranges. '
    'The next bounded diagnostic is covered by standing 600-second short-test authority.')
record=R/'ChatGPT/world_model/SHALLOW_BASELINE_FAILURE_FIXTURE_2026-11-14.md';assert not record.exists()
base=(D/'WORK_RECORD_TEMPLATE.md').read_bytes()+(
    '\n## Administrative closure recovery\n\n'
    'The first close stopped with `AssertionError` at `close_round.py:118: assert raw.count(heading)==1`. '
    'README uses mixed line endings; detecting CRLF elsewhere did not identify the current-capabilities heading\'s LF ending. '
    'The local attestation, preliminary CONTROL and pointer text had been written, but README, the work record, checkpoint and shared ledgers had not. '
    'Their original ledger hashes were rechecked before recovery. The original close and partial CONTROL stay unchanged; '
    'the final checkpoint supersedes its preliminary balance. Recovery uses the heading\'s actual line ending, corrects the pending pointer balance and resumes the unchanged accounting tail once. '
    'Charge the measured 2.3251092 administrative seconds; there is no scientific rerun.\n').encode()
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    path=R/rel;raw=path.read_bytes();old=b'3.57 ordinary non-test seconds remain.'
    assert old in raw.splitlines()[0]
    new=b'1.25 ordinary non-test seconds remain after the retained 2.3251092-second administrative closure failure.'
    write(path,raw.replace(old,new,1))
readme=R/'README.md';raw=readme.read_bytes();heading=b'## Current capabilities'
assert raw.count(heading)==1
position=raw.index(b'\n',raw.index(heading))+1
nl=b'\r\n' if raw[position-2:position]==b'\r\n' else b'\n'
update=('The [shallow-baseline failure comparison](ChatGPT/world_model/SHALLOW_BASELINE_FAILURE_FIXTURE_2026-11-14.md) now reproduces the held terrain failure numerically in a 177,317-cell analytical fixture. The requested surface meets the original ranges, but v145 and v146 return identical failed slope/Hurst and long straight drainage. The new path proposal conflicts at 127 interval cells and falls back safely. Controls, bounds and ranges remain unchanged; the next repair must pass this frozen regression before another real attempt. No new production release or visual acceptance.').encode()
write(readme,raw[:position]+nl+update+nl+raw[position:])
save(D/'ADMINISTRATIVE_RECOVERY.json',dict(status='RESUME_UNCHANGED_ACCOUNTING_TAIL',written_utc=stamp,
    original_close_sha256=sha(D/'close_round.py'),partial_control_sha256=sha(D/'CONTROL.json'),
    failure='AssertionError at close_round.py:118: assert raw.count(heading)==1',
    cause='Mixed file line endings; the exact README heading uses LF.',
    original_ledger_hashes_unchanged=before,administrative_failure_seconds_charged=administrative,
    ordinary_non_test_seconds_remaining=ordinary_remaining,scientific_jobs_repeated=0,
    final_accounting_authority='checkpoint/CHECKPOINT.json'))
tail=original[original.index('O.mkdir()'):]
exec(compile(tail,str(D/'close_round.py')+':unchanged_accounting_tail','exec'))
