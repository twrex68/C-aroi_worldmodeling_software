"""Capture selected unittest output through the existing unittest runner."""
import argparse,io,json,unittest
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);o=ap.parse_args().out;o.mkdir()
log=io.StringIO();suite=unittest.defaultTestLoader.loadTestsFromName('world_model.tests.test_district_connectivity')
r=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
(o/'TESTS.json').write_text(json.dumps(dict(passed=r.wasSuccessful(),tests_run=r.testsRun,
    failures=[(str(t),v) for t,v in r.failures],errors=[(str(t),v) for t,v in r.errors],output=log.getvalue()),indent=2)+'\n',encoding='utf-8')
raise SystemExit(0 if r.wasSuccessful() else 1)
