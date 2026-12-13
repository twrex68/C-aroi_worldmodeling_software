import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from world_model.harness.ticket_budget import charge


class TicketBudgetTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.path = self.root / 'QUEUE.json'
        sample = Path(__file__).resolve().parents[1] / 'harness/QUEUE_SAMPLE.json'
        self.queue = json.loads(sample.read_bytes())
        self.ticket = next(t for t in self.queue['tickets'] if t['status'] == 'in_progress')
        self.ticket['budget'].update(jobs=2, owner_seconds=10)
        self.ticket['used'].update(jobs=0, owner_seconds=0)
        self.path.write_text(json.dumps(self.queue), encoding='utf-8')

    def charge(self, action='reserve', job='test_r1', wall=6, ticket=None):
        charge(action, self.path, self.ticket['id'] if ticket is None else ticket,
               'fixture', job, wall, self.root)

    def state(self):
        return json.loads(self.path.read_bytes())

    def receipt(self, job, seconds):
        stem = self.root / 'fixture' / (job + '_owner')
        stem.parent.mkdir(exist_ok=True)
        stem.with_suffix('.result.json').write_text(json.dumps(dict(
            schema='owned-process-result-v1', elapsed_seconds=seconds,
            start_record=str(stem.with_suffix('.start.json')), accounting=dict(active_processes=0))))

    def test_receipts_count_once_and_job_limit_refusal_is_recorded(self):
        for job, secs in [('test_r1', 2.25), ('test_r2', 3.5)]:
            self.charge(job=job)
            self.receipt(job, secs)
            self.charge('settle', job)
            self.charge('settle', job)
        with self.assertRaisesRegex(ValueError, 'job budget'):
            self.charge(job='test_r3')
        state = self.state()
        t = next(t for t in state['tickets'] if t['id'] == self.ticket['id'])
        self.assertEqual((t['used']['jobs'], t['used']['owner_seconds']), (2, 5.75))
        self.assertEqual(state['refusals'][-1]['job'], 'fixture/test_r3')

    def test_missing_id_interruption_and_remaining_seconds(self):
        with self.assertRaisesRegex(ValueError, 'open ticket'):
            self.charge(ticket='')
        self.charge()
        with self.assertRaisesRegex(ValueError, 'previous owner'):
            self.charge(job='test_r2')
        with self.assertRaises(ValueError):
            self.charge('settle')
        self.receipt('test_r1', 7)
        self.charge('settle')
        with self.assertRaisesRegex(ValueError, 'owner seconds'):
            self.charge(job='test_r2', wall=4)
        self.charge(job='test_r2', wall=3)

    def test_joint_cycle_reserves_wall_and_uses_measured_seconds(self):
        from world_model.harness.harness_dashboard import owner_usage, summarize
        other = next(t for t in self.queue['tickets'] if t is not self.ticket)
        other.update(status='in_progress', used=dict(jobs=0, owner_seconds=0, fix_attempts=0))
        other['budget'].update(jobs=10, owner_seconds=100)
        self.queue['cycle'] = dict(ceiling=dict(jobs=5, owner_seconds=10),
                                   authorized_tickets=[self.ticket['id'], other['id']])
        self.path.write_text(json.dumps(self.queue), encoding='utf-8')
        self.charge(wall=8)
        with self.assertRaisesRegex(ValueError, 'pilot owner seconds'):
            self.charge(ticket=other['id'], job='other_r1', wall=3)
        self.receipt('test_r1', 8)
        self.charge('settle')
        self.charge('settle')
        self.assertEqual(owner_usage(self.state()), dict(jobs=1, owner_seconds=8, pending_seconds=0))
        self.assertFalse(any('allowance' in h for h in summarize(self.state())['halts']))
        self.charge(ticket=other['id'], job='other_r1', wall=2)
