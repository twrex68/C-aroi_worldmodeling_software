"""lf20 focused tests: the constructor texture opt-in and the v152 producer binding.

Runs the two touched test modules in full (every earlier case plus the new
ones), zero skips required. The fresh FULL suite runs separately through
run_contract_tests_v5 because production code changed.
"""
import argparse, io, json, traceback, unittest
from pathlib import Path

p = argparse.ArgumentParser()
for k in ('root', 'work', 'out'):
    p.add_argument('--' + k, type=Path, required=True)
a = p.parse_args(); a.work.mkdir(parents=True, exist_ok=True); a.out.mkdir(parents=True, exist_ok=True)
try:
    stream = io.StringIO()
    suite = unittest.defaultTestLoader.loadTestsFromNames(
        ['world_model.tests.test_network_first', 'world_model.tests.test_network_first_producer'])
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    report = dict(schema='focused-tests-v1', modules=['test_network_first', 'test_network_first_producer'],
                  tests=result.testsRun, failures=len(result.failures), errors=len(result.errors),
                  skipped=len(result.skipped), passed=result.wasSuccessful() and not result.skipped,
                  log_tail=stream.getvalue()[-8000:])
    (a.out / 'REPORT.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: report[k] for k in ('tests', 'failures', 'errors', 'skipped', 'passed')}))
    raise SystemExit(0 if report['passed'] else 1)
except SystemExit:
    raise
except BaseException:
    (a.out / 'FAILURE.txt').write_text(traceback.format_exc(), encoding='utf-8')
    raise
