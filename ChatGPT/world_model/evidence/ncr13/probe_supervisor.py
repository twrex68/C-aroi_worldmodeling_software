"""Run the unchanged failing test alone to distinguish repeatable startup failure."""
from pathlib import Path
import argparse,json,sys,unittest,time
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();start=time.monotonic()
name='world_model.tests.test_supervisor.SupervisorTests.test_supervisor_death_kills_children_and_unlocks_verified_restart'
with (a.out/'TEST_LOG.txt').open('w',encoding='utf-8') as log:
    result=unittest.TextTestRunner(stream=log,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName(name))
(a.out/'PROBE.json').write_text(json.dumps(dict(test=name,passed=result.wasSuccessful(),tests_run=result.testsRun,skips=len(result.skipped),seconds=time.monotonic()-start,threshold_changed=False),indent=2)+'\n',encoding='utf-8')
sys.exit(0 if result.wasSuccessful() and not result.skipped else 1)
