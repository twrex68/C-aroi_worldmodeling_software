"""Ticket-specific admission for the input repair following T002's geographic refusal."""
from pathlib import Path

from .replay_release import MODEL, PRIMARY, REPO, digest, read, require
from .ticket_budget import QUEUE

TICKET, ROUND = 'LP-T002R', 't002r06'
D = MODEL/'evidence'/ROUND
PRIOR = MODEL/'evidence/t00205'
RELEASE = '94ec814768854db86f2a1d2b6904b52e4d7cde924c0f9528f702903d438122e7'
STEPS = {'bind_r2': 'bind_retry.py', 'verify_r1': 'verify.py'}


def acknowledged(queue, ticket, closes):
    if ticket.get('id') != TICKET or ticket.get('author_release') != RELEASE:
        return False
    spec = read(D/'RELEASE.json')
    previous = next((t for t in queue['tickets'] if t['id'] == 'LP-T002'), {})
    return (digest(D/'RELEASE.json') == RELEASE and spec['acknowledged_closes'] == closes
            and spec['budget'] == ticket['budget'] and spec['frozen_inputs'] == ticket['frozen_inputs']
            and ticket['status'] in ('queued', 'in_progress') and ticket['discovered_from'] == previous.get('id')
            and ticket['depends_on'] == ['LP-T001C'] and previous.get('status') == 'blocked'
            and previous['outcome'] == read(PRIOR/'OUTCOME.json')
            and digest(PRIOR/'checkpoint/CHECKPOINT.json') == spec['checkpoint_sha256']
            and all(digest(REPO/asset['path']) == asset['sha256'] for asset in spec['frozen_inputs'])
            and queue['cycle']['authorized_tickets'] == [TICKET] and queue['cycle']['id'] == TICKET
            and queue['cycle']['ceiling'] == dict(jobs=4, owner_seconds=600)
            and not (D/'checkpoint/CHECKPOINT.json').exists())


def scope(queue, ident, round_id, job):
    from .harness_dashboard import CLOSED
    ticket = next(t for t in queue['tickets'] if t['id'] == TICKET)
    closed = sorted((t for t in queue['tickets'] if t['status'] in CLOSED), key=lambda t:t['closed_at'])
    require((ident, round_id) == (TICKET, ROUND) and job in STEPS and ticket['status'] == 'in_progress'
            and acknowledged(queue, ticket, [[t['id'], t['closed_at']] for t in closed[-3:]]),
            'Expected active T002R release against the blocked predecessor')
    require(digest(D/'INPUTS_v2.json') == ticket['input_manifest_sha256']
            and all(digest(REPO/k) == v for k,v in read(D/'INPUTS_v2.json')['files'].items()),
            'T002R input, worker or command identity changed')
    if job == 'bind_r2':
        require(ticket.get('pending_fix_job') == ROUND+'/bind_r2' and ticket.get('last_fix_failed')
                and ticket['used']['fix_attempts'] == 1, 'Expected second fix after first output failure')
    else:
        require(ticket['job_receipts'][ROUND+'/bind_r2']['state'] == 'settled'
                and read(D/'bind_r2_owner.result.json')['exit_code'] == 0 and not ticket['last_fix_failed'],
                'Binding owner must finish first')
    return ticket


def command_for(job):
    py = PRIMARY/'ChatGPT/world_model/.venv/Scripts/python.exe'
    work, out = D/job/'w', D/job/'out'
    return list(map(str, [py, '-B', '-m', 'world_model.owned_process_v4', '--project', REPO, '--cwd', REPO,
        '--work', work, '--out', out, '--report', D/(job+'_owner'), '--memory-bytes', 4294967296,
        '--output-bytes', 3500000, '--min-free-bytes', 68719476736, '--wall-seconds', 120,
        '--cpu-count', 4, '--', py, '-B', D/STEPS[job], '--root', PRIMARY, '--work', work, '--out', out]))


def authorize(project, declaration, worker, job, ident, round_id, report, command, registry_path):
    ticket = scope(read(QUEUE), ident, round_id, job)
    require(Path(project).resolve() == PRIMARY and not registry_path and worker and Path(worker).resolve() == D/STEPS[job]
            and declaration == read(D/'OBLIGATIONS.json') and not declaration.get('accept'),
            'Expected the complete signed tile windows, installed registry and designated reader')
    entry = ticket.get('job_receipts', {}).get(ROUND+'/'+job)
    if command:
        require(list(command) == command_for(job) and Path(report).resolve() == D/(job+'_owner')
                and entry and entry['state'] == 'pending', 'Expected exact pending T002R owner')
    else:
        require(entry is None and Path(report).resolve() == D/(job+'_precheck'), 'Expected fresh T002R precheck')


def check_reservation(queue, ident, key, wall):
    round_id, job = key.split('/')
    scope(queue, ident, round_id, job)
    pre = read(D/(job+'_precheck.obligations.json'))
    require(wall == 120 and pre['allowed'] and not pre['refusals'] and pre['declaration'] == read(D/'OBLIGATIONS.json')
            and pre['tile_input_sha256'] == digest(D/'TILE_INPUT.json') and len(pre['tile_windows']) == 2
            and pre['registry_sha256'] == digest(MODEL/'obligations/REGISTRY.json'), 'Verified tile precheck required')
