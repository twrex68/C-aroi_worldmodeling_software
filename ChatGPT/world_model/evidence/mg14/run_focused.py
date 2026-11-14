"""Run only the new morphology gate and existing actual adapter regression."""
import argparse,contextlib,json,traceback,unittest
from pathlib import Path
p=argparse.ArgumentParser()
for key in ('root','work','out'):p.add_argument('--'+key,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
try:
    suite=unittest.defaultTestLoader.loadTestsFromNames([
        'world_model.tests.test_generated_morphology',
        'world_model.tests.test_bounded_l2_selection.BoundedL2SelectionTests.test_explicit_adapter_publication_resume_and_recipe_custody'])
    with (a.out/'TEST_LOG.txt').open('x',encoding='utf-8') as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
        result=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
    report=dict(passed=result.wasSuccessful(),tests_run=result.testsRun,failures=[v[1] for v in result.failures],
                errors=[v[1] for v in result.errors],skips=result.skipped)
    (a.out/'TESTS.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    assert report['passed'] and not result.skipped
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
