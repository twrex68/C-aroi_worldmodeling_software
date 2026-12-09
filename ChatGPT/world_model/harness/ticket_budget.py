"""Serialize ticket admissions and settle them from immutable supervisor receipts."""
import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import json
import math
import os
from pathlib import Path
import re
from tempfile import NamedTemporaryFile

HERE = Path(__file__).resolve().parent
QUEUE = HERE / 'QUEUE.json'
EVIDENCE = HERE.parent / 'evidence'


def utc():
    return datetime.now(timezone.utc).isoformat()


def publish(path, text):
    with NamedTemporaryFile(dir=path.parent, mode='w', encoding='utf-8', delete=False) as tmp:
        tmp.write(text)
        tmp.flush()
        os.fsync(tmp.fileno())
    os.replace(tmp.name, path)


@contextmanager
def locked_queue(path):
    lock = path.with_suffix('.lock')
    if os.name == 'nt':
        from world_model.windows_job import ExclusiveRunLock
        guard = ExclusiveRunLock(lock)
    else:
        import fcntl
        guard = lock.open('a+b')
        fcntl.flock(guard, fcntl.LOCK_EX)
    with guard:
        queue = json.loads(path.read_bytes())
        yield queue
        publish(path, json.dumps(queue, indent=2, ensure_ascii=False, allow_nan=False) + '\n')


def job_key(round_id, job):
    if not re.fullmatch(r'[a-z0-9_]+', round_id) or not re.fullmatch(r'[a-z]+_r[0-9]+', job):
        raise ValueError('Invalid round or job identity')
    return f'{round_id}/{job}'


def reserve(queue, ticket_id, key, wall):
    from .path_gate import LEDGER, validate_ticket
    from .harness_dashboard import owner_usage
    from . import replay_release
    ticket = next((t for t in queue['tickets'] if t['id'] == ticket_id), None)
    if not ticket or ticket['status'] != 'in_progress':
        raise ValueError('An open ticket ID is required')
    validate_ticket(ticket, {r['instance'] for r in json.loads(LEDGER.read_bytes())['instances']})
    used, budget = ticket['used'], ticket['budget']
    if used['jobs'] >= budget['jobs']:
        raise ValueError('Ticket job budget spent')
    if wall <= 0 or used['owner_seconds'] + wall > budget['owner_seconds']:
        raise ValueError('Requested wall time exceeds remaining owner seconds')
    cycle = queue['cycle']
    ceiling = cycle.get('ceiling')
    if isinstance(ceiling, dict):
        if ticket_id not in cycle['authorized_tickets']:
            raise ValueError('Ticket is outside this pilot cycle')
        usage = owner_usage(queue)
        if usage['jobs'] >= ceiling['jobs']:
            raise ValueError('Pilot job budget spent')
        if usage['owner_seconds'] + usage['pending_seconds'] + wall > ceiling['owner_seconds']:
            raise ValueError('Requested wall time exceeds remaining pilot owner seconds')
        fixes = used['fix_attempts']
        if fixes > budget['fix_attempts'] or fixes and fixes == budget['fix_attempts'] and ticket.get('last_fix_failed'):
            raise ValueError('Ticket fix budget spent')
    if not queue.get('sample') and not cycle.get('ceiling') and ticket_id != 'LP-T000':
        raise ValueError('Author-approved pilot cycle ceiling required')
    if ticket.get('needs_author') and not ticket.get('author_release'):
        raise ValueError('Record the relevant author release before launch')
    if not queue.get('sample'):
        halts = replay_release.admission_halts(queue, ticket)
        if halts:
            raise ValueError('Cycle halted: ' + ' '.join(halts))
        if ticket_id == replay_release.TICKET or key.startswith(replay_release.ROUND+'/'):
            replay_release.check_reservation(queue, ticket_id, key, wall)
        from . import native_release
        if ticket_id == native_release.TICKET or key.startswith(native_release.ROUND+'/'):
            native_release.check_reservation(queue, ticket_id, key, wall)
        from . import dispatch_release
        if ticket_id == dispatch_release.TICKET or key.startswith(dispatch_release.ROUND+'/'):
            dispatch_release.check_reservation(queue, ticket_id, key, wall)
        from . import tile_release
        if ticket_id == tile_release.TICKET or key.startswith(tile_release.ROUND+'/'):
            tile_release.check_reservation(ticket, key, wall)
        from . import tile_repair_release
        if ticket_id == tile_repair_release.TICKET or key.startswith(tile_repair_release.ROUND+'/'):
            tile_repair_release.check_reservation(queue, ticket_id, key, wall)
        from . import order_release
        if ticket_id == order_release.TICKET or key.startswith(order_release.ROUND+'/'):
            order_release.check_reservation(queue, ticket_id, key, wall)
        from . import tile_dispatch_release
        if ticket_id == tile_dispatch_release.TICKET or key.startswith(tile_dispatch_release.ROUND+'/'):
            tile_dispatch_release.check_reservation(queue, ticket_id, key, wall)
    for other in queue['tickets']:
        for prior_key, receipt in other.get('job_receipts', {}).items():
            if prior_key == key:
                raise ValueError('Round/job identity already reserved')
            if receipt['state'] == 'pending' and (
                    other is ticket or prior_key.split('/')[0] == key.split('/')[0]):
                raise ValueError('Settle the previous owner receipt first')
    ticket.setdefault('job_receipts', {})[key] = dict(state='pending', reserved_seconds=wall)
    used['jobs'] += 1


def settle(queue, ticket_id, key, evidence):
    ticket = next((t for t in queue['tickets'] if t['id'] == ticket_id), None)
    entry = (ticket or {}).get('job_receipts', {}).get(key)
    if not entry:
        raise ValueError('Job has no reservation on this ticket')
    receipt = evidence / (key + '_owner.result.json')
    result = json.loads(receipt.read_bytes())
    start = receipt.with_name(receipt.name.replace('.result.json', '.start.json'))
    seconds = result.get('elapsed_seconds')
    if (result.get('schema') != 'owned-process-result-v1'
            or Path(result.get('start_record', '')).resolve() != start.resolve()
            or result.get('accounting', {}).get('active_processes') != 0
            or type(seconds) not in (int, float) or not math.isfinite(seconds) or seconds < 0):
        raise ValueError('A closed, timed owner receipt is required')
    if entry['state'] == 'settled':
        if entry['elapsed_seconds'] != seconds:
            raise ValueError('Recorded owner time changed')
        return
    ticket['used']['owner_seconds'] += seconds
    entry.update(state='settled', elapsed_seconds=seconds)


def charge(action, path, ticket, round_id, job, wall, evidence=EVIDENCE):
    key = job_key(round_id, job)
    refusal = None
    with locked_queue(path) as queue:
        try:
            if action == 'reserve':
                reserve(queue, ticket, key, wall)
            else:
                settle(queue, ticket, key, evidence)
        except (ValueError, OSError) as exc:
            refusal = str(exc)
            queue.setdefault('refusals', []).append(dict(time=utc(), ticket=ticket, job=key,
                                                         action=action, reason=refusal))
    if refusal:
        raise ValueError(refusal)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('action', choices=['reserve', 'settle'])
    ap.add_argument('--ticket', default='')
    ap.add_argument('--round', required=True)
    ap.add_argument('--job', required=True)
    ap.add_argument('--wall', type=int, default=0)
    args = ap.parse_args()
    try:
        charge(args.action, QUEUE, args.ticket, args.round, args.job, args.wall)
    except (OSError, ValueError) as exc:
        ap.exit(1, f'Ticket {args.action} refused: {exc}\n')


if __name__ == '__main__':
    main()
