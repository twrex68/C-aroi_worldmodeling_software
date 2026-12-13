"""The dated B-only acknowledgement and its bounded comparison owners."""
from pathlib import Path
from .replay_release import MODEL, PRIMARY, REPO, digest, read, require

TICKET = 'LP-T001B'
ROUND = 't001b04'
DIRECTORY = MODEL/'evidence'/ROUND
RELEASE = DIRECTORY/'RELEASE.json'
RELEASE_SHA256 = 'cc98aa7847f18d2f23cd257d3c49a59ad86b9ef36a4b1f570c48daf5f244957b'
WORKERS = {'small': DIRECTORY/'compare.py', 'verify': DIRECTORY/'readback.py',
           'tests': MODEL/'evidence/mp22/suite.py'}
WALL = {'small': 180, 'verify': 180, 'tests': 600}
OUTPUT_BYTES = 25165824


def acknowledged(queue, ticket, last_three):
    if (ticket.get('id') != TICKET or ticket.get('author_release') != RELEASE_SHA256
            or ticket.get('depends_on') != ['LP-T001S'] or digest(RELEASE) != RELEASE_SHA256):
        return False
    spec = read(RELEASE)
    if last_three != spec['acknowledged_closes']:
        return False
    prior = next(t for t in queue['tickets'] if t['id'] == spec['prerequisite'])
    s = MODEL/'evidence/t001s04'
    checkpoint = s/'checkpoint/CHECKPOINT.json'
    if prior['status'] != 'pass' or digest(checkpoint) != spec['checkpoint_sha256']:
        return False
    closed = read(checkpoint)
    return (closed['status'] == 'closed' and closed['outcome'] == 'pass'
            and all(digest(s/name) == sha for name,sha in closed['records'].items())
            and all(prior.get(size+'_readback_sha256') == sha == digest(s/(size+'_readback.json'))
                    for size,sha in closed['readbacks'].items()))


def job_spec(job):
    import re
    match = re.fullmatch(r'(small|verify|tests)_r[1-3]', job or '')
    require(match, 'Unreleased B job')
    return match[1]


def check_scope(queue, ticket_id, round_id, job):
    from .harness_dashboard import CLOSED
    from .replay_release import admission_halts
    require((ticket_id, round_id) == (TICKET,ROUND), 'Wrong native repair ticket or round')
    ticket = next(t for t in queue['tickets'] if t['id'] == TICKET)
    closed = sorted((t for t in queue['tickets'] if t['status'] in CLOSED), key=lambda t:t['closed_at'])
    require(acknowledged(queue,ticket,[[t['id'],t['closed_at']] for t in closed[-3:]]),
            'B requires the acknowledged closes and verified S prerequisite')
    require(ticket['status'] == 'in_progress' and ticket.get('author_release') == RELEASE_SHA256
            and not admission_halts(queue,ticket)
            and not (DIRECTORY/'checkpoint/CHECKPOINT.json').exists(), 'Native repair release is closed or held')
    kind = job_spec(job)
    bound = DIRECTORY/ticket.get('input_manifest','INPUTS.json')
    require(ticket.get('input_manifest_sha256') == digest(bound), 'Changed B input manifest')
    for name, expected in read(bound)['files'].items():
        require(digest(REPO/name) == expected, 'Changed B input: '+name)
    return ticket, kind


def command_for(job):
    kind = job_spec(job)
    py = PRIMARY/'ChatGPT/world_model/.venv/Scripts/python.exe'
    work, out = DIRECTORY/job/'w', DIRECTORY/job/'out'
    return list(map(str,[py,'-B','-m','world_model.owned_process_v4','--project',REPO,'--cwd',REPO,
        '--work',work,'--out',out,'--report',DIRECTORY/(job+'_owner'),'--memory-bytes',4294967296,
        '--output-bytes',OUTPUT_BYTES,'--min-free-bytes',68719476736,'--wall-seconds',WALL[kind],
        '--cpu-count',4,'--',py,'-B',WORKERS[kind],'--root',PRIMARY,'--work',work,'--out',out]))


def authorize(project, job, ticket_id, round_id, report, command, receipt):
    from .ticket_budget import QUEUE
    ticket, kind = check_scope(read(QUEUE),ticket_id,round_id,job)
    require(kind in ('small','verify') and Path(project).resolve() == PRIMARY and receipt['case'] == 'east_small'
            and receipt['control_sha256'] == 'db5fd4b9f404e666dca75ca7746e7ab6f7ec96c2d63f60bcb5a32fd77a78a574',
            'B needs the signed east_small crop')
    entry = ticket.get('job_receipts',{}).get(ROUND+'/'+job)
    if command:
        require(list(command) == command_for(job) and Path(report).resolve() == DIRECTORY/(job+'_owner')
                and entry and entry['state'] == 'pending', 'Expected exact pending B owner')
    else:
        require(entry is None and Path(report).resolve() == DIRECTORY/(job+'_precheck'), 'Expected fresh B precheck')
    return dict(ticket=TICKET, round=ROUND, job=job, release_sha256=RELEASE_SHA256)


def check_reservation(queue, ticket_id, key, wall):
    round_id, job = key.split('/')
    _, kind = check_scope(queue,ticket_id,round_id,job)
    pre = read(DIRECTORY/(job+'_precheck.obligations.json'))
    require(wall == WALL[kind] and pre['allowed'] is True and pre['refusals'] == [], 'B precheck or wall differs')
    if kind == 'tests':
        require(pre['declaration'] == read(DIRECTORY/'software.json'), 'Expected software suite declaration')
    else:
        require(pre.get('release') == dict(ticket=TICKET, round=ROUND, job=job, release_sha256=RELEASE_SHA256),
                'Expected B crop precheck')


def active_input(root, out):
    import os
    from world_model.frozen_replay import consumer_input
    from world_model.obligations import declared
    record = declared.record()
    control, receipt = consumer_input(root,'small',record)
    job = out.parent.name
    stem = DIRECTORY/(job+'_owner')
    cmd = command_for(job)
    require(out == DIRECTORY/job/'out' and Path(os.environ['CEAROI_OBLIGATIONS_RECORD']).resolve()
            == stem.with_suffix('.obligations.json') and not stem.with_suffix('.result.json').exists()
            and read(stem.with_suffix('.start.json'))['command'] == cmd[cmd.index('--')+1:]
            and record.get('execution_held') is False
            and record.get('release') == authorize(root,job,TICKET,ROUND,stem,cmd,receipt), 'Expected live B owner')
    return record, control, receipt
