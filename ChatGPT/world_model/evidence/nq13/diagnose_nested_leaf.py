"""Observe the existing full-suite controller failure without changing its gate."""
import argparse
import contextlib
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import time

ap = argparse.ArgumentParser()
for key in ('root', 'work', 'out'):
    ap.add_argument('--' + key, type=Path, required=True)
a = ap.parse_args()
a.work.mkdir(exist_ok=True)
a.out.mkdir(exist_ok=True)
os.environ['NUMBA_CACHE_DIR'] = str(a.work / 'n')
original_popen = subprocess.Popen
events = []


class ObservedPopen(original_popen):
    def __init__(self, args, *positional, **kwargs):
        self.observed = any(str(arg).endswith('run_supervisor_fixture_v1.py') for arg in args)
        if self.observed:
            self.event = {'args': [str(x) for x in args], 'launch_monotonic': time.monotonic()}
            events.append(self.event)
            self.fixture_root = Path(args[args.index('--root') + 1])
            self.fixture_plan = Path(args[args.index('--plan') + 1])
        super().__init__(args, *positional, **kwargs)
        if self.observed:
            self.event.update(pid=self.pid, popen_return_monotonic=time.monotonic())

    def communicate(self, *args, **kwargs):
        result = super().communicate(*args, **kwargs)
        if self.observed:
            self.event.update(communicate_monotonic=time.monotonic(), returncode=self.returncode,
                              stdout=str(result[0]), stderr=str(result[1]))
            files = [self.fixture_plan]
            if self.fixture_root.exists():
                files += sorted(p for p in self.fixture_root.rglob('*')
                                if p.is_file() and p.suffix in ('.json', '.txt', '.jsonl'))
            self.event['fixture_files'] = {
                str(p.relative_to(self.fixture_root.parent)): p.read_text(encoding='utf-8', errors='replace')
                for p in files if p.stat().st_size <= 1024 * 1024}
            (a.out / 'CONTROLLER.json').write_text(json.dumps(events, indent=2), encoding='utf-8')
        return result


subprocess.Popen = ObservedPopen
sys.argv = ['run_contract_tests_v5.py', '--report', str(a.out / 'TESTS.json')]
try:
    with (a.out / 'TEST_LOG.txt').open('w', encoding='utf-8') as log:
        with contextlib.redirect_stdout(log), contextlib.redirect_stderr(log):
            import unittest
            from world_model.tests.test_supervisor import SupervisorTests
            suite = unittest.TestSuite([SupervisorTests('test_supervisor_death_kills_children_and_unlocks_verified_restart')])
            result = unittest.TextTestRunner(stream=log, verbosity=2).run(suite)
            (a.out / 'TESTS.json').write_text(json.dumps({'passed': result.wasSuccessful(), 'tests_run': result.testsRun, 'failures': [(str(t), r) for t, r in result.failures], 'errors': [(str(t), r) for t, r in result.errors]}), encoding='utf-8')
            raise SystemExit(0 if result.wasSuccessful() else 1)
finally:
    subprocess.Popen = original_popen
    (a.out / 'CONTROLLER.json').write_text(json.dumps(events, indent=2), encoding='utf-8')

