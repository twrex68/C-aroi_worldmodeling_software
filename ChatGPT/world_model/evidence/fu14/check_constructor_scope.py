"""Execute the discriminating complete-constructor regression, not Cëaroi terrain."""
import argparse,io,json,traceback,unittest
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
try:
    import world_model.tests.test_scoped_requested_execution as cases
    log=io.StringIO();result=unittest.TextTestRunner(stream=log,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName(
        'ScopedRequestedExecutionTests.test_complete_constructor_above_default_size',cases))
    (a.out/'TEST_LOG.txt').write_text(log.getvalue(),encoding='utf-8')
    (a.out/'TEST.json').write_text(json.dumps(dict(passed=result.wasSuccessful(),tests=result.testsRun,
        skipped=result.skipped,fixture_cells=513*513,saved_terrain=False,real_candidate_retried=False),indent=2)+'\n',encoding='utf-8')
    assert result.wasSuccessful() and not result.skipped,log.getvalue()
except BaseException:
    (a.out/'ERROR.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
