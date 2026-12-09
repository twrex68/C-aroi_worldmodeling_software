"""Verify the release admits the named ticket only and preserves the other cycle breakers."""
import argparse
from copy import deepcopy
from pathlib import Path

from world_model.harness import harness_dashboard as dashboard, tile_release as scope
from world_model.harness.replay_release import NO_PROGRESS, admission_halts, read
from world_model.harness.ticket_budget import QUEUE
from world_model.safe_io import write_new_json


def check():
    q = read(QUEUE)
    t = next(t for t in q['tickets'] if t['id'] == scope.TICKET)
    closes = read(scope.RELEASE)['acknowledged_closes']
    assert dashboard.summarize(q)['halts'] == [NO_PROGRESS] and not admission_halts(q, t)
    for mutation in (dict(id='LP-T003'), dict(depends_on=[]), dict(author_release='proceed'), dict(status='pass')):
        assert not scope.acknowledged(q, t | mutation, closes)
    assert not scope.acknowledged(q, t, closes[:-1])
    altered = deepcopy(q)
    next(x for x in altered['tickets'] if x['id'] == 'LP-T001C')['status'] = 'blocked'
    assert NO_PROGRESS in admission_halts(altered, t)
    altered = deepcopy(q)
    altered['cycle']['gate_exceptions'] = 2
    assert admission_halts(altered, t) == ['More than one gate exception this cycle.']
    assert NO_PROGRESS in admission_halts(q, next(x for x in q['tickets'] if x['id'] == 'LP-T003'))
    assert not scope.acknowledged(q | {'cycle': dict(q['cycle'], authorized_tickets=[scope.TICKET, 'LP-T003'])}, t, closes)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for option in ('root', 'work', 'out'):
        parser.add_argument('--' + option, required=True, type=Path)
    args = parser.parse_args()
    check()
    write_new_json(args.out/'RESULT.json', dict(passed=True, release=scope.RELEASE_SHA256,
        checks=['exact live release', 'wrong ticket', 'wrong dependency', 'wrong release', 'closed ticket',
                'different closes', 'failed prerequisite', 'unrelated breaker survives', 'other ticket held',
                'expanded cycle scope refused']))