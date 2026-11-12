"""Small actual-sampler regression run with durable failure evidence."""
from pathlib import Path
import argparse,os,unittest,json,io,traceback,sys
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);ap.add_argument('--cache',type=Path,required=True);a=ap.parse_args();a.out.mkdir();a.cache.mkdir(parents=True);os.environ['NUMBA_CACHE_DIR']=str(a.cache)
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
suite=unittest.defaultTestLoader.loadTestsFromName('world_model.tests.test_observed_source_context');stream=io.StringIO();result=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite)
(a.out/'TESTS.json').write_text(json.dumps(dict(passed=result.wasSuccessful(),tests_run=result.testsRun,output=stream.getvalue(),skips=len(result.skipped)),indent=2)+'\n',encoding='utf-8')
print(stream.getvalue());raise SystemExit(0 if result.wasSuccessful() else 1)
