"""Admit only the four bounded owners consuming the closed LP-T002R input."""
from pathlib import Path

from .replay_release import MODEL, PRIMARY, REPO, digest, read, require
from .ticket_budget import QUEUE
from .tile_repair_release import D as REPAIR

TICKET, ROUND = 'LP-T002S', 't002s06'
D = MODEL / 'evidence' / ROUND
RELEASE = '8ce6d43eb057035551ceb91fa51525312abc650aa7171f5226cce14aeb554b2d'
BUNDLE = REPAIR / 'bind_r2/out/BOUND.json'
STEPS = {'clean_r1':'dispatch.py', 'prefix_r1':'dispatch.py', 'resume_r1':'dispatch.py', 'verify_r1':'verify.py'}


def acknowledged(queue, ticket, closes):
    if ticket.get('id') != TICKET or ticket.get('author_release') != RELEASE:
        return False
    spec = read(D/'RELEASE.json')
    prior = next((t for t in queue['tickets'] if t['id'] == 'LP-T002R'), {})
    cycle = queue['cycle']
    return (digest(D/'RELEASE.json') == RELEASE and ticket['status'] in ('queued','in_progress')
            and closes == spec['acknowledged_closes'] and ticket['depends_on'] == spec['depends_on']
            and ticket['budget'] == spec['budget'] and prior.get('status') == 'pass'
            and prior['outcome'] == read(REPAIR/'OUTCOME.json')
            and digest(REPAIR/'checkpoint/CHECKPOINT.json') == spec['checkpoint_sha256']
            and digest(BUNDLE) == spec['bundle_sha256'] == prior['outcome']['bundle_sha256']
            and cycle['id'] == TICKET and cycle['authorized_tickets'] == [TICKET]
            and cycle['ceiling'] == {k:spec['budget'][k] for k in ('jobs','owner_seconds')}
            and cycle['status'] == 'active' and cycle['gate_exceptions'] == 0
            and not (D/'checkpoint/CHECKPOINT.json').exists())


def scope(queue, ticket_id, round_id, job):
    from .harness_dashboard import CLOSED
    require((ticket_id,round_id) == (TICKET,ROUND) and job in STEPS, 'Unreleased district dispatch')
    ticket = next(t for t in queue['tickets'] if t['id'] == TICKET)
    closed = sorted((t for t in queue['tickets'] if t['status'] in CLOSED), key=lambda t:t['closed_at'])
    require(ticket['status'] == 'in_progress' and acknowledged(queue,ticket,[[t['id'],t['closed_at']] for t in closed[-3:]]),
            'Bounded dispatch release or closed prerequisite differs')
    manifest = D/'INPUTS.json'
    require(digest(manifest) == ticket['input_manifest_sha256'] and
            all(digest(REPO/k) == v for k,v in read(manifest)['files'].items()), 'Dispatch inputs or software changed')
    for prior in STEPS:
        if prior == job:
            break
        require(ticket['job_receipts'][ROUND+'/'+prior]['state'] == 'settled'
                and read(D/(prior+'_owner.result.json'))['exit_code'] == 0, 'Earlier dispatch step did not pass')
    return ticket


def authorize(project, declaration, worker, job, ident, round_id, report, command, registry_path):
    ticket = scope(read(QUEUE),ident,round_id,job)
    require(Path(project).resolve() == PRIMARY and not registry_path and worker and Path(worker).resolve() == D/STEPS[job]
            and declaration == read(REPAIR/'OBLIGATIONS.json') and not declaration.get('accept'),
            'Full qualified windows and exact consumer required')
    entry = ticket.get('job_receipts',{}).get(ROUND+'/'+job)
    if not command:
        require(entry is None and Path(report).resolve() == D/(job+'_precheck'), 'Fresh precheck required')
        return
    py = PRIMARY/'ChatGPT/world_model/.venv/Scripts/python.exe'
    work, out = D/job/'w', D/job/'out'
    expected = [py,'-B','-m','world_model.owned_process_v4','--project',REPO,'--cwd',REPO,'--work',work,
                '--out',out,'--report',D/(job+'_owner'),'--memory-bytes',4294967296,'--output-bytes',3500000,
                '--min-free-bytes',68719476736,'--wall-seconds',120,'--cpu-count',4,'--',py,'-B',D/STEPS[job],
                '--root',PRIMARY,'--work',work,'--out',out]
    require(entry and entry['state'] == 'pending' and list(command) == list(map(str,expected))
            and Path(report).resolve() == D/(job+'_owner'), 'Exact reserved dispatch owner required')


def check_reservation(queue, ticket_id, key, wall):
    round_id, job = key.split('/')
    scope(queue,ticket_id,round_id,job)
    pre = read(D/(job+'_precheck.obligations.json'))
    require(wall == 120 and pre['allowed'] and not pre['refusals'] and pre['declaration'] == read(REPAIR/'OBLIGATIONS.json')
            and pre['registry_sha256'] == digest(MODEL/'obligations/REGISTRY.json')
            and pre['saved_bundle_sha256'] == digest(BUNDLE) and len(pre['tile_windows']) == 2,
            'Normal geographic precheck against the saved controls required')
