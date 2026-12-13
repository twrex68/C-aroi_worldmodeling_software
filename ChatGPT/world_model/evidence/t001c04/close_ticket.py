"""Reconcile the C owners, read this chat's usage once and verify the terminal queue."""
import json
import os
from pathlib import Path
import re
import subprocess
from world_model.evidence.t001b04.close_ticket import usage_at_close
from world_model.harness import dispatch_release as c, harness_dashboard as dashboard
from world_model.harness.queue import run
from world_model.harness.replay_release import digest, read, require
from world_model.harness.ticket_budget import QUEUE
from world_model.safe_io import write_new_json


def main():
    folder = c.DIRECTORY
    prefix = folder.relative_to(c.REPO).as_posix()+'/'
    before = read(QUEUE)
    ticket = next(t for t in before['tickets'] if t['id'] == c.TICKET)
    baseline = json.loads(subprocess.check_output(['git','show',read(c.RELEASE)['prerequisite_commit']+
        ':'+QUEUE.relative_to(c.REPO).as_posix()],cwd=c.REPO))
    other = lambda q: [t for t in q['tickets'] if t['id'] != c.TICKET]
    require(other(before) == other(baseline) and before['progress'] == baseline['progress']
            and before['cycle'] == baseline['cycle'], 'Unrelated queue history changed')
    require(ticket['status'] == 'in_progress', 'C must be open')
    usage = dashboard.owner_usage(before)
    control = read(folder/'CONTROL.json')
    jobs = {}
    for ctl in control['jobs']:
        job = ctl['id']
        stem = folder/(job+'_owner')
        charge = ticket['job_receipts'][c.ROUND+'/'+job]
        owner = read(stem.with_suffix('.result.json'))
        cmd = c.command_for(job)
        require(read(stem.with_suffix('.start.json'))['command'] == cmd[cmd.index('--')+1:]
                and charge['state'] == 'settled' and charge['elapsed_seconds'] == owner['elapsed_seconds']
                and owner['accounting']['active_processes'] == 0 and ctl['ticket'] == c.TICKET
                and digest(folder/(job+'_source.py')) == ctl['sha256'] == digest(c.REPO/ctl['worker']),
                'Owner, snapshot or charge differs: '+job)
        for suffix in ('precheck','owner'):
            gate = read(folder/(job+'_'+suffix+'.obligations.json'))
            require(gate['allowed'] and not gate['refusals'], 'Obligations refusal: '+job)
            if c.STEPS[job][0]:
                require(gate['execution_held'] is False and gate['release'] == dict(ticket=c.TICKET,
                    round=c.ROUND,job=job,release_sha256=c.RELEASE_SHA256), 'Crop release differs')
        jobs[job] = dict(exit_code=owner['exit_code'], owner_seconds=owner['elapsed_seconds'],
                         retained_bytes=owner['logical_output_bytes'])
    used = ticket['used']
    require(usage['pending_seconds'] == 0 and len(jobs) == used['jobs'] == len(ticket['job_receipts'])
            and sum(v['owner_seconds'] for v in jobs.values()) == used['owner_seconds']
            and usage['jobs'] == dashboard.owner_usage(baseline)['jobs']+len(jobs)
            and abs(usage['owner_seconds']-dashboard.owner_usage(baseline)['owner_seconds']-used['owner_seconds'])<1e-8
            and before['cycle']['gate_exceptions'] == control['attempts_started'] == control['layouts_started'] == 0,
            'Ticket or cycle accounting differs')
    failed = next((j for j in jobs if jobs[j]['exit_code'] != 0), None)
    status = 'fail' if failed else 'pass'
    lines = [f'LP-T001C | {status.upper()} | 4 December 2026', '']
    crops = {}
    for size in ('small','large'):
        job = size+'verify_r1'
        if job not in jobs or jobs[job]['exit_code'] != 0:
            continue
        path = folder/job/'out/RESULT.json'
        result = read(path)
        require(result['passed'] and result['case']=='east_'+size, 'Missing independent readback')
        orders = result['orders']
        stats = orders['forward']
        require(orders['restart']['built'] == ['LP-E024'] and orders['interrupted']['built'] == ['LP-E008']
                and all(orders[name]['files']==stats['files'] and orders[name]['unserved']==0
                        for name in ('forward','reverse','restart')), 'Dispatch readback differs')
        crops[size] = dict(readback=path.relative_to(c.REPO).as_posix(), sha256=digest(path),
            plain_npy_sha256=result['plain_npy_sha256'], cells=stats['cells'], exits=stats['exits'],
            fixed_exact=stats['fixed_exact'], exit_arcs_sha256=stats['exit_arcs_sha256'])
        lines.extend([f"{result['case']}   {stats['cells']:,} cells   {stats['exits']} exits   "
                      f"{stats['fixed_exact']:,} fixed heights exact", 'PLAIN.npy SHA-256 '+result['plain_npy_sha256']])
    if status == 'pass':
        tests = read(folder/'tests_r1/out/RESULT.json')
        require(list(jobs)==list(c.STEPS) and len(crops)==2 and tests['passed'], 'Incomplete C pass')
        evidence = prefix+'READBACK.json'
        write_new_json(c.REPO/evidence,dict(passed=True,crops=crops, method='network_first_native',
            producer='l3_plains_stage_v154',orders=['forward','reverse','restart'],rebuilt_after_restart=['LP-E024'],
            placement=read(folder/'largeverify_r1/out/RESULT.json')['archived_placement']))
        lines += ['', 'Forward and reverse dispatch used the v154 network_first_native method and exact float64 parent.',
            'Each constructor owner stopped the third dispatch after saving FRONT.npy and its signed receipt.',
            'A fresh owner resumed from a byte-identical copy of those two files and built only LP-E024.',
            'Independent readers reopened all six completed assemblies, their front, plain, two limits and receipts,',
            'and both interrupted fronts. All fields, fixed heights, physical D8 routes and exit arcs matched.',
            f"{tests['tests']} affected software checks passed with zero skips."]
    else:
        diagnostic = folder/failed/'out/FAILURE.txt'
        if not diagnostic.exists():
            diagnostic = folder/failed/'out/TESTS.txt'
        if not diagnostic.exists():
            diagnostic = folder/(failed+'_owner.result.json')
        evidence = diagnostic.relative_to(c.REPO).as_posix()
        lines += ['', 'Stopped at '+failed+'. Evidence in '+evidence+'.']
    lines += ['', 'The western strip preserves the failed 90 degree front placement against the prescribed 270 degrees.',
        'Toe column 389, 804,756 edited cells. Crest-to-both-toes asymmetry is untested.',
        'Both signed crop controls carried the collision and river rulings through the normal obligations gate.',
        'The release digest check caught a transcription error before admission. The digest was corrected before opening C.',
        'Production and full attempts 26/27 stay held. Zero new production or accepted area, bindings or qualifications.', '']
    for job, entry in jobs.items():
        lines.append(f"{job}   exit {entry['exit_code']}   {entry['owner_seconds']:.6f} owner seconds")
    lines.extend([f"C used {used['jobs']}/8 jobs, {used['owner_seconds']:.6f}/1,800 owner seconds and {used['fix_attempts']} ticket fixes.",
        f"Cycle used {usage['jobs']}/20 jobs and {usage['owner_seconds']:.6f}/4,500 owner seconds, zero pending and zero exceptions."])
    # The B helper selects CODEX_THREAD_ID from the environment and reads its latest completed event.
    token = usage_at_close()
    if 'raw_total' in token:
        token['basis'] = 'Latest completed usage event in this fresh chat at C close.'
        lines.append('Close tokens: {raw_total:,} raw, {cached_input:,} cached, {new_input_plus_output:,} raw minus cached.'.format(**token))
    else:
        lines.append('Close token reading unavailable: '+token['reason'])
    write_new_json(folder/'USAGE.json',token)
    with (folder/'RESULT.txt').open('x',encoding='utf8') as report:
        report.write('\n'.join(lines)+'\n')
    outcome = dict(status=status,evidence=evidence,summary=prefix+'RESULT.txt',jobs=jobs,ticket_used=used,
        cycle_used=usage,token_usage=prefix+'USAGE.json',changed_rows=[],km2_production=0,km2_accepted=0,
        attempts_started=0,layouts_started=0,ledger_disposition={
            'LP-E008':'Archived wrong-side front witness. Placement fails.',
            'LP-E024':('Supported two-crop dispatch and restart verified.' if status=='pass' else 'C replay incomplete.')+
                      ' Production binding and qualification held.'})
    write_new_json(folder/'OUTCOME.json',outcome)
    run('close',QUEUE,c.TICKET,status,outcome)
    live = read(QUEUE)
    count = run('check',QUEUE)
    closed = next(t for t in live['tickets'] if t['id']==c.TICKET)
    require(other(live)==other(baseline) and closed['status']==status and closed['outcome']==outcome
            and live['progress']==baseline['progress'] and dashboard.owner_usage(live)==usage,
            'C close changed prior records or accounting')
    view = dashboard.summarize(live)
    page = QUEUE.with_name('DASHBOARD.html')
    normalize = lambda s: re.sub(r'rendered \d{4}-\d\d-\d\d \d\d:\d\d','rendered TIME',s)
    require(normalize(page.read_text(encoding='utf8'))==normalize(dashboard.html_view(live,view,QUEUE))
            and 'Three tickets in a row closed without moving the progress number.' in view['halts'],
            'Dashboard differs or cycle halt disappeared')
    (folder/'DASHBOARD.txt').write_text(dashboard.text_view(live,view)+'\n',encoding='utf8')
    line = (f'**4 December, LP-T001C {status.upper()}.** '+('Both frozen v154 crops matched in both orders and after restart from the saved front. '
            if status=='pass' else 'The supported comparison stopped. ')+
            f"{len(jobs)} jobs used {used['owner_seconds']:.6f} owner seconds. Production and attempts 26/27 stay held. "
            '[Readback and charges](ChatGPT/world_model/evidence/t001c04/RESULT.txt)')
    log = c.REPO/'AGENTS_LOG.md'
    original = log.read_bytes()
    log.write_bytes((line+'\n\n').encode('utf8')+original)
    files = [p for p in folder.iterdir() if p.is_file()]
    for job in jobs:
        files += [p for p in (folder/job/'out').rglob('*') if p.is_file()]
    files += [QUEUE,page]
    checkpoint = folder/'checkpoint/CHECKPOINT.json'
    write_new_json(checkpoint,dict(ticket=c.TICKET,status='closed',outcome=status,crops=crops,
        ticket_used=used,cycle_usage=usage,queue_tickets_verified=count,dashboard_verified=True,halts=view['halts'],
        prior_tickets_exact=True,changed_rows=[],km2_production=0,km2_accepted=0,gate_exceptions=0,
        records={p.relative_to(c.REPO).as_posix():digest(p) for p in files}))
    require(all(digest(c.REPO/k)==v for k,v in read(checkpoint)['records'].items()), 'C checkpoint readback differs')
    print('\n'.join(lines))
    print(count, 'tickets and rendered dashboard verified.')


if __name__ == '__main__':
    main()
