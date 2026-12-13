"""Open and close terrain tickets and regenerate the adjacent progress view."""
import argparse
import json
import math
from pathlib import Path

from . import harness_dashboard as dashboard
from .path_gate import validate
from .replay_release import admission_halts
from .ticket_budget import QUEUE, locked_queue, publish, utc


def transition(queue, ident, status, outcome=None):
    validate(queue)
    tickets = {t['id']: t for t in queue['tickets']}
    if ident not in tickets:
        raise ValueError('Unknown ticket')
    t = tickets[ident]
    if status == 'in_progress':
        if t['status'] != 'queued':
            raise ValueError('Only queued tickets can open')
        if not queue['cycle'].get('ceiling'):
            raise ValueError('Set the author-approved pilot cycle ceiling before opening a ticket')
        if isinstance(queue['cycle']['ceiling'], dict) and ident not in queue['cycle']['authorized_tickets']:
            raise ValueError('Ticket is outside this pilot cycle')
        halts = admission_halts(queue, t)
        if halts:
            raise ValueError('Cycle halted: ' + ' '.join(halts))
        if t.get('needs_author') and not t.get('author_release'):
            raise ValueError('Record the relevant author release first')
        if any(tickets[d]['status'] != 'pass' for d in t.get('depends_on', [])):
            raise ValueError('A prerequisite is still open or failed')
        t['opened_at'] = utc()
    elif status in dashboard.CLOSED:
        if t['status'] != 'in_progress' and not (status == 'blocked' and t['status'] == 'queued'):
            raise ValueError('Invalid close transition')
        if any(r['state'] == 'pending' for r in t.get('job_receipts', {}).values()):
            raise ValueError('Settle the owner receipts before closing')
        if not isinstance(outcome, dict) or not str(outcome.get('evidence') or '').strip():
            raise ValueError('Close requires saved evidence')
        areas = [outcome.get(k, 0) for k in ('km2_production', 'km2_accepted')]
        changed = outcome.get('changed_rows', [])
        if (not isinstance(changed, list) or any(r not in t['ledger_rows'] for r in changed)
                or len(changed) != len(set(changed))):
            raise ValueError('Progress must identify distinct rows on this ticket')
        if any(type(a) not in (int, float) or not math.isfinite(a) or a < 0 for a in areas):
            raise ValueError('Area increments must be finite and nonnegative')
        if areas[1] and not outcome.get('acceptance_record'):
            raise ValueError('Accepted area requires an author acceptance record')
        progress = queue['progress']
        moved_rows = set(progress.get('changed_rows', []))
        moved_rows.update(changed)
        progress.update(changed_rows=sorted(moved_rows), ledger_rows_changed=len(moved_rows))
        for k, delta in zip(('km2_production', 'km2_accepted'), areas):
            progress[k] += delta
        used = outcome.get('cycle_used')
        resource_cycle = isinstance(queue['cycle'].get('ceiling'), dict)
        if resource_cycle:
            if used != dashboard.owner_usage(queue):
                raise ValueError('Cycle usage must agree with the launcher receipts')
        elif not resource_cycle and queue['cycle'].get('ceiling') and (
                type(used) not in (int, float) or not math.isfinite(used) or used < queue['cycle']['used']):
            raise ValueError('Record current cumulative cycle usage')
        if used is not None and not resource_cycle:
            queue['cycle']['used'] = used
        t.update(closed_at=utc(), moved_progress=bool(changed or areas[0]), agents=[], outcome=outcome)
    else:
        raise ValueError('Unknown transition')
    t['status'] = status


def run(action, path, ticket=None, status=None, outcome=None):
    if action == 'check':
        return validate(json.loads(path.read_bytes()))
    with locked_queue(path) as queue:
        if action != 'render':
            transition(queue, ticket, 'in_progress' if action == 'open' else status, outcome)
        validate(queue)
        page = dashboard.html_view(queue, dashboard.summarize(queue), path)
        publish(path.with_name('DASHBOARD.html'), page)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('action', choices=['check', 'render', 'open', 'close'])
    ap.add_argument('ticket', nargs='?')
    ap.add_argument('--status', choices=dashboard.CLOSED)
    ap.add_argument('--outcome', type=Path)
    args = ap.parse_args()
    try:
        count = run(args.action, QUEUE, args.ticket, args.status,
                    json.loads(args.outcome.read_bytes()) if args.outcome else None)
        if count is not None:
            print(f'{count} tickets passed the path gate')
    except (OSError, ValueError) as exc:
        ap.exit(1, f'{exc}\n')


if __name__ == '__main__':
    main()
