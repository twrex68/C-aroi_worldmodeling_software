from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from world_model.harness import harness_dashboard as dashboard
from world_model.harness.path_gate import validate
from world_model.harness.queue import QUEUE, run, transition


class HarnessQueueTests(unittest.TestCase):
    def setUp(self):
        self.queue = json.loads(QUEUE.read_bytes())
        self.ticket = deepcopy(self.queue['tickets'][1])
        self.ticket.update(status='queued', depends_on=[], needs_author=False)
        self.queue['tickets'] = [self.ticket]
        self.queue['cycle'].update(ceiling=100, used=0, gate_exceptions=0)

    def test_real_queue_membership_and_required_fields(self):
        self.assertGreaterEqual(validate(json.loads(QUEUE.read_bytes())), 18)
        for field in ('ledger_rows', 'consuming_step', 'pass', 'stop', 'budget'):
            with self.subTest(field=field):
                bad = deepcopy(self.queue)
                del bad['tickets'][0][field]
                with self.assertRaises(ValueError):
                    validate(bad)
        self.ticket['ledger_rows'] = ['LP-E999']
        with self.assertRaises(ValueError):
            validate(self.queue)

    def test_author_and_cycle_guards(self):
        ident = self.ticket['id']
        self.queue['cycle']['ceiling'] = None
        with self.assertRaisesRegex(ValueError, 'ceiling'):
            transition(self.queue, ident, 'in_progress')
        self.queue['cycle']['ceiling'] = 100
        self.ticket['needs_author'] = True
        with self.assertRaisesRegex(ValueError, 'release'):
            transition(self.queue, ident, 'in_progress')

    def test_render_open_close_and_terminal_state(self):
        ident = self.ticket['id']
        with TemporaryDirectory() as temp:
            path = Path(temp) / 'QUEUE.json'
            path.write_text(json.dumps(self.queue), encoding='utf-8')
            run('open', path, ident)
            page = path.with_name('DASHBOARD.html')
            self.assertIn('1 in progress, 0 queued', page.read_text(encoding='utf-8'))
            run('close', path, ident, 'pass', dict(evidence='saved comparison', cycle_used=2,
                                                   changed_rows=['LP-E008'], km2_production=2))
            state = json.loads(path.read_bytes())
            self.assertEqual(state['progress']['ledger_rows_changed'], 1)
            self.assertIn('1 / 1', page.read_text(encoding='utf-8'))
            with self.assertRaises(ValueError):
                run('open', path, ident)

    def test_sample_and_live_views_agree_on_counts(self):
        for path in (QUEUE, QUEUE.with_name('QUEUE_SAMPLE.json')):
            queue = dashboard.load(path)
            s = dashboard.summarize(queue)
            text = dashboard.text_view(queue, s)
            html = dashboard.html_view(queue, s, path)
            self.assertIn(f"{s['closed']}/{len(queue['tickets'])} closed", text)
            self.assertIn(f"{s['closed']} / {len(queue['tickets'])}", html)
            self.assertEqual('Sample data for layout only' in html, bool(queue.get('sample')))
