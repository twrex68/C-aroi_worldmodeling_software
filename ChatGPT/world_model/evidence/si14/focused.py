"""Existing in-process unittest runner, temporary analytical fixtures only."""
import argparse,json,unittest
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
suite=unittest.defaultTestLoader.loadTestsFromNames(['world_model.tests.test_scoped_requested_execution'])
with (a.out/'TEST_LOG.txt').open('w',encoding='utf-8') as log:
    result=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
(a.out/'TESTS.json').write_text(json.dumps(dict(passed=result.wasSuccessful(),tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),skips=len(result.skipped)),indent=2),encoding='utf-8')
raise SystemExit(0 if result.wasSuccessful() else 1)
