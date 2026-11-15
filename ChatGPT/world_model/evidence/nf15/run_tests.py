"""nf15 worker: run the new network-first unit tests, or the whole world_model suite with --all in NF15_SUITE."""
import argparse,io,json,os,sys,time,traceback,unittest
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
try:
    whole=Path(__file__).with_name('SUITE_ALL').exists() and a.out.parent.name.startswith('tests_r2')
    loader=unittest.TestLoader()
    suite=loader.discover(str(a.root/'ChatGPT/world_model/tests'),top_level_dir=str(a.root/'ChatGPT')) if whole else loader.loadTestsFromNames(['world_model.tests.test_network_first','world_model.tests.test_network_first_producer'])
    stream=io.StringIO();start=time.perf_counter();result=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite)
    (a.out/'LOG.txt').write_text(stream.getvalue(),encoding='utf-8')
    report=dict(passed=result.wasSuccessful(),whole_suite=whole,tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),skipped=len(result.skipped),
        seconds=time.perf_counter()-start,failed=[str(t) for t,_ in result.failures+result.errors])
    (a.out/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    if not result.wasSuccessful():sys.exit(1)
except SystemExit:raise
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
