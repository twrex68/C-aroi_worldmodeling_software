"""Admission for the two supported-dispatch comparisons released on 4 December."""
from pathlib import Path

from .replay_release import MODEL, PRIMARY, REPO, digest, read, require

TICKET = 'LP-T001C'
ROUND = 't001c04'
DIRECTORY = MODEL/'evidence'/ROUND
RELEASE = DIRECTORY/'RELEASE.json'
RELEASE_SHA256 = 'a43e691c58e6398eb3ceccd073bbeaaea030aafa651e1de0391658c8fb55ac44'
B = MODEL/'evidence/t001b04'
S = MODEL/'evidence/t001s04'
# Each step consumes the settled output of the preceding step.
STEPS = {size+action+'_r1': (size, worker) for size in ('small', 'large')
         for action, worker in (('', 'dispatch.py'), ('resume', 'dispatch.py'), ('verify', 'readback.py'))}
STEPS['tests_r1'] = (None, 'checks.py')
WALL = 180
OUTPUT_BYTES = 25165824


def acknowledged(queue, ticket, last_three):
    if (ticket.get('id') != TICKET or ticket.get('author_release') != RELEASE_SHA256
            or ticket.get('depends_on') != ['LP-T001B'] or digest(RELEASE) != RELEASE_SHA256):
        return False
    spec = read(RELEASE)
    if last_three != spec['acknowledged_closes']:
        return False
    prior = next((t for t in queue['tickets'] if t['id'] == 'LP-T001B'), {})
    path = B/'checkpoint/CHECKPOINT.json'
    if prior.get('status') != 'pass' or digest(path) != spec['checkpoint_sha256']:
        return False
    checkpoint = read(path)
    evidence = B/'verify_r1/out/READBACK.json'
    return (checkpoint['status'] == 'closed' and checkpoint['outcome'] == 'pass'
            and prior.get('outcome') == read(B/'OUTCOME.json')
            and all(digest(file) == checkpoint['records'][file.relative_to(REPO).as_posix()]
                    for file in (evidence, B/'OUTCOME.json'))
            and read(evidence)['passed'] and read(evidence)['direct_and_frozen_stages_exact'])


def check_scope(queue, ticket_id, round_id, job):
    from .harness_dashboard import CLOSED
    from .replay_release import admission_halts
    require((ticket_id, round_id) == (TICKET, ROUND) and job in STEPS, 'Unreleased C job')
    ticket = next(t for t in queue['tickets'] if t['id'] == TICKET)
    closes = sorted((t for t in queue['tickets'] if t['status'] in CLOSED), key=lambda t:t['closed_at'])
    require(acknowledged(queue, ticket, [[t['id'],t['closed_at']] for t in closes[-3:]])
            and not admission_halts(queue, ticket) and ticket['status'] == 'in_progress'
            and not (DIRECTORY/'checkpoint/CHECKPOINT.json').exists(), 'C release held')
    manifest = DIRECTORY/'INPUTS.json'
    require(digest(manifest) == ticket.get('input_manifest_sha256'), 'Changed C manifest')
    for rel, identity in read(manifest)['files'].items():
        require(digest(REPO/rel) == identity, 'Changed C input: '+rel)
    for earlier in STEPS:
        if earlier == job:
            break
        entry = ticket.get('job_receipts', {}).get(ROUND+'/'+earlier, {})
        require(entry.get('state') == 'settled' and read(DIRECTORY/(earlier+'_owner.result.json'))['exit_code'] == 0
                and read(DIRECTORY/earlier/'out/RESULT.json')['passed'], 'Prior C step must pass: '+earlier)
    return ticket


def command_for(job):
    py = PRIMARY/'ChatGPT/world_model/.venv/Scripts/python.exe'
    work, out = DIRECTORY/job/'w', DIRECTORY/job/'out'
    worker = DIRECTORY/STEPS[job][1]
    return list(map(str, [py, '-B', '-m', 'world_model.owned_process_v4', '--project', REPO, '--cwd', REPO,
        '--work', work, '--out', out, '--report', DIRECTORY/(job+'_owner'), '--memory-bytes', 4294967296,
        '--output-bytes', OUTPUT_BYTES, '--min-free-bytes', 68719476736, '--wall-seconds', WALL,
        '--cpu-count', 4, '--', py, '-B', worker, '--root', PRIMARY, '--work', work, '--out', out]))


def authorize(project, job, ticket_id, round_id, report, command, receipt):
    from .ticket_budget import QUEUE
    from world_model.frozen_replay_controls import IDENTITIES
    ticket = check_scope(read(QUEUE), ticket_id, round_id, job)
    size, _ = STEPS[job]
    require(size and Path(project).resolve() == PRIMARY and receipt['case'] == 'east_'+size
            and receipt['control_sha256'] == IDENTITIES[size], 'Wrong signed C crop')
    entry = ticket.get('job_receipts', {}).get(ROUND+'/'+job)
    if command:
        require(list(command) == command_for(job) and Path(report).resolve() == DIRECTORY/(job+'_owner')
                and entry and entry['state'] == 'pending', 'Expected exact pending C owner')
    else:
        require(entry is None and Path(report).resolve() == DIRECTORY/(job+'_precheck'), 'Expected fresh C precheck')
    return dict(ticket=TICKET, round=ROUND, job=job, release_sha256=RELEASE_SHA256)


def check_reservation(queue, ticket_id, key, wall):
    round_id, job = key.split('/')
    check_scope(queue, ticket_id, round_id, job)
    pre = read(DIRECTORY/(job+'_precheck.obligations.json'))
    require(wall == WALL and pre['allowed'] and not pre['refusals'], 'C precheck or wall differs')
    if STEPS[job][0]:
        require(pre.get('release') == dict(ticket=TICKET, round=ROUND, job=job, release_sha256=RELEASE_SHA256)
                and pre.get('execution_held') is False, 'Expected C crop release')
    else:
        require(pre['declaration'] == read(DIRECTORY/'software.json'), 'Expected software checks')


def active_input(root, work, out):
    import os
    from world_model.evidence.t001a04.replay import check_window
    from world_model.frozen_replay import consumer_input
    from world_model.obligations import declared
    job = out.parent.name
    size, _ = STEPS[job]
    check_window(root, size)
    record = declared.record()
    control, receipt = consumer_input(root, size, record)
    stem = DIRECTORY/(job+'_owner')
    cmd = command_for(job)
    require(out == DIRECTORY/job/'out' and work == out.parent/'w'
            and Path(os.environ['CEAROI_OBLIGATIONS_RECORD']).resolve() == stem.with_suffix('.obligations.json')
            and not stem.with_suffix('.result.json').exists()
            and read(stem.with_suffix('.start.json'))['command'] == cmd[cmd.index('--')+1:]
            and record.get('execution_held') is False
            and record.get('release') == authorize(root,job,TICKET,ROUND,stem,cmd,receipt), 'Expected live C owner')
    return size, control, receipt
