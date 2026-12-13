"""Admission of the author's two frozen LP-T001A successor comparisons."""
import hashlib
import json
from pathlib import Path

MODEL = Path(__file__).resolve().parents[1]
REPO = MODEL.parents[1]
PRIMARY = REPO.parents[2]
TICKET = 'LP-T001S'
ROUND = 't001s04'
DIRECTORY = MODEL / 'evidence' / ROUND
RELEASE = DIRECTORY / 'RELEASE_v2.json'
RELEASE_SHA256 = '30817c52a178f879931f3ff02636621b9c85fdb8e15a8faf4d2d2d302b783d38'
JOBS = ('small_r1', 'large_r1')
NO_PROGRESS = 'Three tickets in a row closed without moving the progress number.'


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def released(ticket):
    return (ticket.get('id') == TICKET and ticket.get('author_release') == RELEASE_SHA256
            and RELEASE.is_file() and digest(RELEASE) == RELEASE_SHA256)


def admission_halts(queue, ticket):
    from .harness_dashboard import CLOSED, summarize
    halts = summarize(queue)['halts']
    if NO_PROGRESS in halts and (released(ticket) or ticket.get('id') in ('LP-T001B','LP-T001C','LP-T002','LP-T002R','LP-T002S','LP-T003')):
        from . import dispatch_release, native_release, tile_release, tile_repair_release, tile_dispatch_release, order_release
        closed = sorted((t for t in queue['tickets'] if t['status'] in CLOSED),
                        key=lambda t: t['closed_at'])
        last_three = [[t['id'], t['closed_at']] for t in closed[-3:]]
        if (released(ticket) and last_three == read(RELEASE)['acknowledged_closes']
                or native_release.acknowledged(queue, ticket, last_three)
                or dispatch_release.acknowledged(queue, ticket, last_three)
                or tile_release.acknowledged(queue, ticket, last_three)
                or tile_repair_release.acknowledged(queue, ticket, last_three)
                or tile_dispatch_release.acknowledged(queue, ticket, last_three)
                or order_release.acknowledged(queue, ticket, last_three)):
            halts.remove(NO_PROGRESS)
    return halts


def job_scope(queue, job):
    ticket = next(t for t in queue['tickets'] if t['id'] == TICKET)
    require(released(ticket) and ticket['status'] == 'in_progress' and job in JOBS
            and TICKET in queue['cycle']['authorized_tickets'], 'No open release for this crop')
    require(not (DIRECTORY/'checkpoint/CHECKPOINT.json').exists(), 'Closed comparison round')
    if job == JOBS[1]:
        small = ticket.get('job_receipts', {}).get(ROUND+'/small_r1', {})
        path = DIRECTORY/'small_readback.json'
        require(small.get('state') == 'settled' and path.is_file()
                and ticket.get('small_readback_sha256') == digest(path)
                and read(path)['passed'] is True, 'The small saved-output readback must pass first')
    return ticket


def command_for(job):
    python = PRIMARY/'ChatGPT/world_model/.venv/Scripts/python.exe'
    work, out = DIRECTORY/job/'w', DIRECTORY/job/'out'
    return list(map(str, [python, '-B', '-m', 'world_model.owned_process_v4',
        '--project', REPO, '--cwd', REPO, '--work', work, '--out', out,
        '--report', DIRECTORY/(job+'_owner'), '--memory-bytes', 4294967296,
        '--output-bytes', 25165824, '--min-free-bytes', 68719476736, '--wall-seconds', 300,
        '--cpu-count', 4, '--', python, '-B', MODEL/'frozen_replay.py',
        '--root', PRIMARY, '--work', work, '--out', out]))


def check_files(release, case):
    for relative, expected in release['files'].items():
        require(digest(REPO/relative) == expected, 'Released file identity differs: '+relative)
    evidence = PRIMARY/'ChatGPT/world_model/evidence'
    preflight = evidence/'jn21/PREFLIGHT.json'
    require(digest(preflight) == '448c84dcf1ef8c0c37903e3dd8b9c249f40899d2571cbdfbbad1b0b87ced9fe5',
            'Historical preflight identity differs')
    pinned = read(preflight)['pinned']
    for relative in ['rc21/chart_r2/out/CHART.npz','rc21/verify_r3/out/OUTSIDE.npz','pr21/verify.py',
                     'pr21/verify_r2/out/VERIFY.json','pr21/repair_r2/out/REPAIR.json',
                     f'pr21/repair_r2/out/REPAIR_{case}.json', f'pr21/repair_r2/out/REPAIR_{case}_LIMITS.npz']:
        path = evidence/relative
        require(digest(path) == pinned[path.relative_to(PRIMARY).as_posix()],
                'Historical input identity differs: '+relative)


def authorize(project, job, ticket_id, round_id, report, command, receipt):
    from .ticket_budget import QUEUE
    require((ticket_id, round_id) == (TICKET, ROUND) and Path(project).resolve() == PRIMARY
            and report is not None, 'Frozen comparison has no matching execution release')
    ticket = job_scope(read(QUEUE), job)
    release = read(RELEASE)
    require(receipt['control_sha256'] == release['jobs'][job]['control_sha256']
            and receipt['case'] == release['jobs'][job]['case'], 'Released crop identity differs')
    entry = ticket.get('job_receipts', {}).get(ROUND+'/'+job)
    if command:
        require(Path(report).resolve() == DIRECTORY/(job+'_owner')
                and list(command) == command_for(job), 'Exact owned replay command and report required')
        require(entry and entry['state'] == 'pending', 'Owned replay requires its pending reservation')
    else:
        require(Path(report).resolve() == DIRECTORY/(job+'_precheck') and entry is None,
                'Fresh crop precheck required before reservation')
    check_files(release, receipt['case'])
    return dict(ticket=TICKET, round=ROUND, job=job, release_sha256=RELEASE_SHA256)


def check_reservation(queue, ticket_id, key, wall):
    round_id, job = key.split('/')
    require(ticket_id == TICKET and round_id == ROUND and wall == 300, 'Unreleased replay reservation')
    job_scope(queue, job)
    pre = read(DIRECTORY/(job+'_precheck.obligations.json'))
    require(pre.get('allowed') is True and pre.get('execution_held') is False and not pre['refusals']
            and pre.get('release') == dict(ticket=TICKET, round=ROUND, job=job, release_sha256=RELEASE_SHA256)
            and pre['replay_input']['control_sha256'] == read(RELEASE)['jobs'][job]['control_sha256'],
            'Signed crop precheck required for reservation')
