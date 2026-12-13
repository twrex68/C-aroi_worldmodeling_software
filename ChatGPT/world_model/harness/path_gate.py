"""Validate terrain tickets against the maintained LP ledger."""
import json
from pathlib import Path

LEDGER = Path(__file__).resolve().parents[1] / 'obligations/records/out/LEDGER.json'
STATES = {'queued', 'in_progress', 'pass', 'fail', 'blocked'}


def required_text(record, key):
    value = record.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f'{key} must contain text')


def validate_ticket(ticket, known_rows):
    for key in ('id', 'title', 'consuming_step', 'pass', 'stop'):
        required_text(ticket, key)
    rows = ticket.get('ledger_rows')
    if (not isinstance(rows, list) or not rows or any(r not in known_rows for r in rows)
            or len(rows) != len(set(rows))):
        raise ValueError(f"{ticket['id']}: unique, existing ledger_rows required")
    if ticket.get('status') not in STATES:
        raise ValueError(f"{ticket['id']}: unknown status")
    budget = ticket.get('budget')
    if not isinstance(budget, dict):
        raise ValueError('budget required')
    for key in ('jobs', 'owner_seconds', 'fix_attempts', 'subagents'):
        n = budget.get(key)
        minimum = 1 if key in ('jobs', 'owner_seconds') else 0
        if type(n) is not int or n < minimum or (minimum == 0 and n > 2):
            raise ValueError(f'{key} budget invalid')
    if ticket.get('type') == 'research':
        required_text(ticket, 'consumer')
        required_text(ticket, 'measured_gap')


def validate(queue):
    known = {r['instance'] for r in json.loads(LEDGER.read_bytes())['instances']}
    ids = set()
    for ticket in queue['tickets']:
        validate_ticket(ticket, known)
        if ticket['id'] in ids:
            raise ValueError(f"Duplicate ticket {ticket['id']}")
        deps = ticket.get('depends_on', [])
        if not isinstance(deps, list) or any(dep not in ids for dep in deps):
            raise ValueError(f"{ticket['id']}: dependencies must be earlier tickets")
        ids.add(ticket['id'])
    cycle = queue.get('cycle', {})
    ceilings = cycle.get('ceiling')
    if isinstance(ceilings, dict):
        if any(type(ceilings.get(k)) is not int or ceilings[k] <= 0 for k in ('jobs', 'owner_seconds')):
            raise ValueError('Positive pilot job and owner-second ceilings required')
        scope = cycle.get('authorized_tickets')
        if not isinstance(scope, list) or not scope or len(scope) != len(set(scope)) or not set(scope) <= ids:
            raise ValueError('Pilot cycle must name distinct existing tickets')
    return len(ids)
