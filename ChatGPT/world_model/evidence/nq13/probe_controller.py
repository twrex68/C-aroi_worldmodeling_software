"""Regression for the retained null-completion controller traceback."""
import argparse
import contextlib
import io
import json
from pathlib import Path
import unittest
from world_model.tests.test_supervisor import SupervisorTests

ap = argparse.ArgumentParser()
for key in ('root', 'work', 'out'):
    ap.add_argument('--' + key, type=Path, required=True)
a = ap.parse_args()
a.work.mkdir()
a.out.mkdir()
suite = unittest.TestSuite([SupervisorTests('test_controller_reports_failed_worker_without_masking_cause')])
log = io.StringIO()
result = unittest.TextTestRunner(stream=log, verbosity=2).run(suite)
(a.out / 'TEST_LOG.txt').write_text(log.getvalue(), encoding='utf-8')
(a.out / 'TESTS.json').write_text(json.dumps({'passed': result.wasSuccessful(), 'tests_run': result.testsRun,
    'failures': [(str(t), r) for t, r in result.failures], 'errors': [(str(t), r) for t, r in result.errors]}), encoding='utf-8')
raise SystemExit(0 if result.wasSuccessful() else 1)
