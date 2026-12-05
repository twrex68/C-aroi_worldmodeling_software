"""Settle the B outcome from immutable receipts and verify the rendered queue."""
import os
import json
from pathlib import Path
import re

from world_model.harness import harness_dashboard as dashboard
from world_model.harness import native_release as b
from world_model.harness.path_gate import validate
from world_model.harness.queue import run
from world_model.harness.ticket_budget import QUEUE
from world_model.safe_io import write_new_json

FOLDER = b.DIRECTORY


def usage_at_close():
    # Read only this chat's latest completed usage event. Never estimate tokens.
    thread = os.environ.get('CODEX_THREAD_ID','')
    try:
        if not re.fullmatch(r'[0-9a-fA-F-]{36}',thread):
            raise ValueError('Fresh chat identifier unavailable')
        sessions = Path(os.environ.get('CODEX_HOME',Path.home()/'.codex'))/'sessions'
        log, = sessions.glob('*/*/*/*-'+thread+'.jsonl')
        latest = None
        with log.open('rb') as stream:
            for line in stream:
                if b'"token_count"' not in line:
                    continue
                try:
                    row=json.loads(line)
                except json.JSONDecodeError:
                    continue
                payload=row.get('payload',{})
                if row.get('type')=='event_msg' and payload.get('type')=='token_count':
                    values=(payload.get('info') or {}).get('total_token_usage')
                    if values is not None:
                        latest=row['timestamp'],values
        if latest is None:
            raise ValueError('No completed usage event')
        stamp, values = latest
        total, cached = values['total_tokens'],values['cached_input_tokens']
        return dict(thread=thread,timestamp=stamp,basis='Latest completed usage event at B close',
                    raw_total=total,cached_input=cached,new_input_plus_output=total-cached)
    except (OSError,ValueError,KeyError) as exc:
        return dict(thread=thread,available=False,reason=str(exc))


def main():
    q=b.read(QUEUE)
    ticket=next(t for t in q['tickets'] if t['id']==b.TICKET)
    assert ticket['status']=='in_progress'
    prior=[t for t in q['tickets'] if t['status'] in dashboard.CLOSED]
    assert b.acknowledged(q,ticket,[[t['id'],t['closed_at']] for t in sorted(prior,key=lambda t:t['closed_at'])[-3:]])
    usage=dashboard.owner_usage(q)
    assert usage['pending_seconds']==0
    jobs={}
    for key, entry in ticket['job_receipts'].items():
        job=key.split('/')[1]
        owner=b.read(FOLDER/(job+'_owner.result.json'))
        gate=b.read(FOLDER/(job+'_owner.obligations.json'))
        ctl,=[row for row in b.read(FOLDER/'CONTROL.json')['jobs'] if row['id']==job]
        assert gate['allowed'] and not gate['refusals']
        assert entry['state']=='settled' and entry['elapsed_seconds']==owner['elapsed_seconds']
        assert owner['accounting']['active_processes']==0
        assert b.digest(FOLDER/(job+'_source.py'))==ctl['sha256']
        cmd=b.command_for(job)
        assert b.read(FOLDER/(job+'_owner.start.json'))['command']==cmd[cmd.index('--')+1:]
        jobs[job]=dict(exit_code=owner['exit_code'],seconds=owner['elapsed_seconds'],
                       retained_bytes=owner['logical_output_bytes'])
    assert len(jobs)==ticket['used']['jobs'] and sum(j['seconds'] for j in jobs.values())==ticket['used']['owner_seconds']
    assert (usage['jobs']==len(jobs)+2 and abs(usage['owner_seconds']-33.59214210000209-ticket['used']['owner_seconds'])<1e-8
            and q['cycle']['gate_exceptions']==0 and q['cycle']['ceiling']==dict(jobs=20,owner_seconds=4500))
    check=b.read(FOLDER/'verify_r1/out/READBACK.json')
    assert check['passed'] and check['direct_and_frozen_stages_exact'] and check['cells']==96000 and check['exits']==141
    attestation=b.MODEL/'attestations/20261204_lp_t001b_local.json'
    tested=b.read(attestation)
    assert tested['skipped']==tested['errors']==tested['failures']==[] and tested['suite']=='all'
    assert all(b.digest(b.REPO/path)==sha for path,sha in tested['files'].items())
    assert b.digest(FOLDER/'S_obligations_gate.py')=='5953c1b6665ed94eb4ed3f205ec8229bf13427d4d6e6f9b448cb2f84cd4a511b'
    token=usage_at_close()
    write_new_json(FOLDER/'USAGE.json',token)
    prefix=FOLDER.relative_to(b.REPO).as_posix()+'/'
    outcome=dict(status='pass',evidence=prefix+'verify_r1/out/READBACK.json',summary=prefix+'RESULT.txt',
        method='network_first_native',producer='l3_plains_stage_v154',attestation=attestation.relative_to(b.REPO).as_posix(),
        jobs=jobs,ticket_used=ticket['used'],cycle_used=usage,token_usage=prefix+'USAGE.json',
        ledger_disposition={'LP-E008':'Historical wrong-side witness; no new front or bank qualification.',
                            'LP-E024':'Supported native repair on the frozen crop. Instance dispatch and bank qualification remain held.'},
        changed_rows=[],km2_production=0,km2_accepted=0,attempts_started=0,layouts_started=0)
    write_new_json(FOLDER/'OUTCOME.json',outcome)
    token_line=('Close tokens: {raw_total:,} raw, {cached_input:,} cached input, {new_input_plus_output:,} raw minus cached.'.format(**token)
                if 'raw_total' in token else 'Close token reading unavailable: '+token['reason'])
    lines=['LP-T001B | PASS | 4 December 2026','',
        'The supported network_first_native method binds producer v154 to network_first_v2.construct with pit_repair_parent_m.',
        'The v154 patcher reproduces its output exactly. The full v153 byte prefix, unnamed network method and every named form passed compatibility checks.',
        'Profile dispatch retains the float64 parent, height and both bounds in a resumable component journal.',
        'The diagnostic worker used the same named adapter entry on frozen parent-panel noise, metric and taper. Both calls used the archived crop forest.',
        f"Independent disk readback: {check['cells']:,} cells, {check['exits']} declared exits, {check['fixed_cells_exact']:,} exact fixed heights.",
        *(k+' NPY SHA-256 '+v for k,v in check['files'].items()),
        'All three fields matched the direct call and the frozen historical arrays bit for bit. The saved height also matched S.',
        'The archived west front still faces 90 degrees against the prescribed 270. Toe column 389, 804,756 edited cells; physical asymmetry untested.',
        'Fresh lookups: 63 LP-E008 and 67 LP-E024 rulings. The signed small control binds R43-1 and D-112; both local river clips are empty.',
        f"Full v5 suite: {tested['tests_run']} tests, zero failures, errors or skips. {tested['working_source_identities_verified']:,} working identities rechecked.",
        'The attestation records the working tree against its base revision. The prerequisite work was already uncommitted.',
        '',*(f"{key}: exit {val['exit_code']}, {val['seconds']:.6f} owner seconds." for key,val in jobs.items()),
        'The first comparison worker omitted output-directory creation. The fresh owner produced no files in out. The retry created out and retained traceback handling.',
        'The first full suite ran 816 tests with one failure and zero skips. The profile index lacked the two signed S companions. The second fix classified those two exact files as LP pilot system contracts.',
        f"B used {len(jobs)} / 8 jobs and {ticket['used']['owner_seconds']:.6f} / 1,800 owner seconds, with {ticket['used']['fix_attempts']} recorded fix attempt(s).",
        f"Cycle used {usage['jobs']} / 20 jobs and {usage['owner_seconds']:.6f} / 4,500 owner seconds, zero pending seconds and zero gate exceptions.",
        'The B-only acknowledgement names the three preceding closes and the verified S checkpoint. C needs a fresh author release.',
        'Zero new district bindings, bank qualifications, production area, accepted area, full attempts or layouts. Production and attempts 26/27 stay held.',
        token_line]
    with (FOLDER/'RESULT.txt').open('x', encoding='utf8') as f:
        f.write('\n'.join(lines)+'\n')
    run('close',QUEUE,b.TICKET,'pass',outcome)
    live=b.read(QUEUE)
    n=validate(live)
    assert all(t in live['tickets'] for t in prior)
    c=next(t for t in live['tickets'] if t['id']=='LP-T001C')
    assert c['status']=='queued' and c['needs_author'] and not c.get('author_release')
    assert live['progress']==q['progress'] and dashboard.owner_usage(live)==usage
    view=dashboard.summarize(live)
    assert 'Three tickets in a row closed without moving the progress number.' in view['halts']
    page=QUEUE.with_name('DASHBOARD.html')
    strip=lambda s:re.sub(r'rendered \d{4}-\d\d-\d\d \d\d:\d\d','rendered TIME',s)
    assert strip(page.read_text(encoding='utf8'))==strip(dashboard.html_view(live,view,QUEUE))
    (FOLDER/'DASHBOARD.txt').write_text(dashboard.text_view(live,view)+'\n',encoding='utf8')
    with (b.REPO/'AGENTS_LOG.md').open('a',encoding='utf8') as f:
        f.write(f"\n4 December 2026. LP-T001B passed. Native producer v154 and the named adapter reproduced 96,000 cells, 141 exits and both float64 bounds. {tested['tests_run']} tests passed with zero skips. {len(jobs)} jobs, {ticket['used']['owner_seconds']:.6f} owner seconds. C and production held. [Readback and attestation](ChatGPT/world_model/evidence/t001b04/RESULT.txt)\n")
    files=[p for p in FOLDER.iterdir() if p.is_file() and p.suffix not in ('.lock',)]
    files += [FOLDER/'verify_r1/out/READBACK.json',*(FOLDER/'small_r2/out').glob('*'),*FOLDER.glob('tests_*/out/TESTS.json'),
              attestation,QUEUE,page]
    checkpoint=FOLDER/'checkpoint/CHECKPOINT.json'
    checkpoint.parent.mkdir(exist_ok=True)
    write_new_json(checkpoint,dict(status='closed',ticket=b.TICKET,outcome='pass',ticket_used=ticket['used'],
        cycle_usage=usage,queue_tickets_verified=n,dashboard_verified=True,dashboard_halts=view['halts'],
        changed_rows=[],km2_production=0,km2_accepted=0,gate_exceptions=0,
        records={p.relative_to(b.REPO).as_posix():b.digest(p) for p in files}))
    assert all(b.digest(b.REPO/k)==v for k,v in b.read(checkpoint)['records'].items())
    print(n,'tickets and dashboard verified.',token_line)


if __name__=='__main__':
    main()
