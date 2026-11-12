"""Run the affected readiness suite with saved, unbuffered failure output."""
from pathlib import Path
import argparse,json,unittest
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);out=ap.parse_args().out;out.mkdir()
suite=unittest.defaultTestLoader.loadTestsFromName('world_model.tests.test_production_readiness')
with (out/'PROGRESS.txt').open('x',encoding='utf-8',buffering=1) as f:
 result=unittest.TextTestRunner(stream=f,verbosity=2).run(suite)
passed=result.wasSuccessful() and not result.skipped
(out/'TESTS.json').write_text(json.dumps(dict(passed=passed,tests_run=result.testsRun,skips=len(result.skipped)),indent=2)+'\n',encoding='utf-8')
raise SystemExit(0 if passed else 1)
