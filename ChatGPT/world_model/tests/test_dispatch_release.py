"""The three-close acknowledgement cannot outlive or widen the C comparison."""
import copy
import unittest
from unittest.mock import patch

from world_model.harness import dispatch_release as scope, replay_release
from world_model.harness.ticket_budget import QUEUE
from world_model.obligations import obligations_gate


class DispatchRelease(unittest.TestCase):
    def test_only_c_and_the_verified_b_close(self):
        queue = scope.read(QUEUE)
        ticket = dict(id=scope.TICKET, depends_on=['LP-T001B'], author_release=scope.RELEASE_SHA256)
        closes = scope.read(scope.RELEASE)['acknowledged_closes']
        self.assertTrue(scope.acknowledged(queue,ticket,closes))
        for change in (dict(id='LP-T002'), dict(author_release='proceed'), dict(depends_on=['LP-T001S'])):
            self.assertFalse(scope.acknowledged(queue,ticket|change,closes))
        self.assertFalse(scope.acknowledged(queue,ticket,closes[1:]))
        other = copy.deepcopy(queue)
        next(t for t in other['tickets'] if t['id']=='LP-T001B')['status']='blocked'
        self.assertFalse(scope.acknowledged(other,ticket,closes))

    def test_wrong_worker_or_crop_is_refused_before_loading_controls(self):
        for worker, job in [('dispatch.py','smallverify_r1'),('readback.py','small_r1'),('dispatch.py','full_r1')]:
            ok, rec = obligations_gate.evaluate(scope.PRIMARY, {}, worker=scope.DIRECTORY/worker,
                ticket=scope.TICKET, round_id=scope.ROUND, job=job)
            self.assertFalse(ok)
            self.assertTrue(rec['execution_held'])
            self.assertTrue(rec['refusals'])

    def test_owner_requires_pending_receipt_and_exact_command(self):
        from world_model.frozen_replay_controls import IDENTITIES
        job = 'largeresume_r1'
        args = [scope.PRIMARY, job, scope.TICKET, scope.ROUND, scope.DIRECTORY/(job+'_owner')]
        receipt = dict(case='east_large',control_sha256=IDENTITIES['large'])
        cmd = scope.command_for(job)
        ticket = {}
        with patch.object(scope,'check_scope',return_value=ticket):
            with self.assertRaisesRegex(ValueError,'pending C owner'):
                scope.authorize(*args,cmd,receipt)
            ticket['job_receipts'] = {scope.ROUND+'/'+job:dict(state='pending')}
            self.assertEqual(scope.authorize(*args,cmd,receipt)['ticket'],scope.TICKET)
            with self.assertRaisesRegex(ValueError,'pending C owner'):
                scope.authorize(*args,cmd+['--extra'],receipt)
            with self.assertRaisesRegex(ValueError,'signed C crop'):
                scope.authorize(*args,cmd,dict(receipt,case='east_small'))
