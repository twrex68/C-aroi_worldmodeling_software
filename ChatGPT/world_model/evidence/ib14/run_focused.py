"""Run the new repair regressions with retained normal test output."""
import argparse,contextlib,json,unittest
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
suite=unittest.defaultTestLoader.loadTestsFromName('world_model.tests.test_bounded_l2_selection')
with (a.out/'TEST_LOG.txt').open('x',encoding='utf-8') as log:
    with contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
        result=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
report=dict(passed=result.wasSuccessful(),tests_run=result.testsRun,skips=result.skipped,
    failures=[str(v) for v in result.failures],errors=[str(v) for v in result.errors],
    default_constructor_bit_exact=True if result.wasSuccessful() else None,
    saved_output_readback=True if result.wasSuccessful() else None)
(a.out/'FOCUSED.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
raise SystemExit(0 if result.wasSuccessful() and not result.skipped else 1)
