"""Reuse nf15/run_tests.py's in-process unittest receipt for the support repair."""
import argparse
import io
import json
import time
import traceback
import unittest
from pathlib import Path

p = argparse.ArgumentParser()
for name in ('root', 'work', 'out'):
    p.add_argument('--' + name, type=Path, required=True)
a = p.parse_args()
a.work.mkdir()
a.out.mkdir()
try:
    started = time.perf_counter()
    suite = unittest.defaultTestLoader.loadTestsFromName('world_model.tests.test_network_first_producer')
    stream = io.StringIO()
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    (a.out/'LOG.txt').write_text(stream.getvalue(), encoding='utf-8')
    report = dict(passed=result.wasSuccessful() and not result.skipped,
        tests=result.testsRun, failures=len(result.failures), errors=len(result.errors),
        skips=len(result.skipped), seconds=time.perf_counter()-started)
    (a.out/'REPORT.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(report))
    raise SystemExit(0 if report['passed'] else 1)
except SystemExit:
    raise
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(), encoding='utf-8')
    raise


