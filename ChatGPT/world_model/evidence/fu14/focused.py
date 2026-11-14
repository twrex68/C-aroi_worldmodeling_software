"""Exercise scoped authority/default refusal before the complete existing suite."""
import argparse,hashlib,io,json,traceback,unittest
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
try:
    modules=['world_model.tests.test_scoped_requested_execution','world_model.tests.test_inland_execution']
    log=io.StringIO();suite=unittest.defaultTestLoader.loadTestsFromNames(modules)
    result=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
    (a.out/'TEST_LOG.txt').write_text(log.getvalue(),encoding='utf-8')
    report=dict(passed=result.wasSuccessful() and not result.skipped,tests=result.testsRun,skipped=result.skipped,
        failures=len(result.failures),errors=len(result.errors),full_suite=False,
        code={rel:hashlib.sha256((a.root/rel).read_bytes()).hexdigest() for rel in (
            'ChatGPT/world_model/district_carver.py','ChatGPT/world_model/tests/test_scoped_requested_execution.py')})
    (a.out/'FOCUSED.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    assert report['passed'],log.getvalue()
except BaseException:
    (a.out/'ERROR.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
