"""The frozen replay acknowledgement and launch arguments belong to one ticket."""
import unittest
from unittest.mock import patch

from world_model.harness import replay_release as scope
from world_model.harness.ticket_budget import QUEUE
from world_model.frozen_replay_controls import IDENTITIES


class SuccessorRelease(unittest.TestCase):
    def setUp(self):
        closed = [dict(id=ident, closed_at=stamp, status=status, moved_progress=False)
                  for (ident, stamp), status in zip(scope.read(scope.RELEASE)['acknowledged_closes'],
                                                     ('pass','fail','blocked'), strict=True)]
        self.queue = dict(tickets=closed, cycle=dict(ceiling=dict(jobs=20,owner_seconds=4500),
                                                     authorized_tickets=[scope.TICKET]))
        self.ticket = dict(id=scope.TICKET, status='in_progress', author_release=scope.RELEASE_SHA256,
                           budget=dict(jobs=2, owner_seconds=600), used=dict(jobs=0, owner_seconds=0))
        self.queue['tickets'].append(self.ticket)

    def test_halt_acknowledges_only_the_three_named_closes_and_release(self):
        self.assertEqual(scope.admission_halts(self.queue, self.ticket), [])
        for changed in [dict(id='LP-T001B'), dict(author_release='proceed')]:
            self.assertIn(scope.NO_PROGRESS, scope.admission_halts(self.queue, self.ticket | changed))
        self.queue['cycle']['gate_exceptions'] = 2
        self.assertTrue(scope.admission_halts(self.queue, self.ticket))
        self.queue['tickets'][0]['closed_at'] += '0'
        self.assertIn(scope.NO_PROGRESS, scope.admission_halts(self.queue, self.ticket))

    def test_command_requires_pending_owner_exact_worker_and_live_scope(self):
        original = scope.read
        with patch.object(scope, 'read', side_effect=lambda path: self.queue if path == QUEUE else original(path)), \
             patch.object(scope, 'job_scope', return_value=self.ticket), patch.object(scope, 'check_files'):
            job = 'small_r1'
            owner = scope.DIRECTORY/(job+'_owner')
            args = (scope.PRIMARY, job, scope.TICKET, scope.ROUND)
            command = scope.command_for(job)
            receipt = dict(case='east_small', control_sha256=IDENTITIES['small'])
            with self.assertRaisesRegex(ValueError, 'pending reservation'):
                scope.authorize(*args, owner, command, receipt)
            self.ticket['job_receipts'] = {scope.ROUND+'/'+job: dict(state='pending')}
            self.assertEqual(scope.authorize(*args, owner, command, receipt)['release_sha256'], scope.RELEASE_SHA256)
            for cmd in (command+['--extra'], command[:-1]+['different-output'], ['unrelated.py']):
                with self.assertRaisesRegex(ValueError, 'Exact owned replay'):
                    scope.authorize(*args, owner, cmd, receipt)
            with self.assertRaisesRegex(ValueError, 'execution release'):
                scope.authorize(scope.PRIMARY, job, 'LP-T001B', scope.ROUND, owner, command, receipt)
            with self.assertRaisesRegex(ValueError, 'crop identity'):
                scope.authorize(*args, owner, command, receipt | dict(case='east_large'))

    def test_large_and_reservation_identity_guards(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as tmp, patch.object(scope, 'DIRECTORY', Path(tmp)):
            with self.assertRaisesRegex(ValueError, 'small saved-output readback'):
                scope.job_scope(self.queue, 'large_r1')
            self.assertIs(scope.job_scope(self.queue, 'small_r1'), self.ticket)
            self.ticket['status'] = 'pass'
            with self.assertRaisesRegex(ValueError, 'No open release'):
                scope.job_scope(self.queue, 'small_r1')
        # Scope validation happens before the reservation can consume another ticket's budget.
        with self.assertRaisesRegex(ValueError, 'Unreleased replay reservation'):
            scope.check_reservation(self.queue, 'LP-T001B', scope.ROUND+'/small_r1', 300)
        with self.assertRaisesRegex(ValueError, 'Unreleased replay reservation'):
            scope.check_reservation(self.queue, scope.TICKET, 'other/small_r1', 300)
