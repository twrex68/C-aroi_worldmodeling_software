"""Run the registry's real-LP regression checks against the D-111 source profile."""
import argparse
import json
import os
from pathlib import Path
import sys
import unittest

from current_inputs import BOX, MODEL, verify_inputs
from world_model.obligations import declared


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True)
    args,_=p.parse_known_args()
    declared.require_inside('lp',BOX,root=Path(os.environ['CEAROI_ROOT']))
    verify_inputs()
    sys.path.insert(0,str(MODEL/'obligations'))
    suite=unittest.defaultTestLoader.loadTestsFromName('check_on_lp_rasters')
    args.out.mkdir(exist_ok=True,parents=True)
    with (args.out/'NATIVE_RUN.txt').open('w',encoding='utf-8') as stream:
        result=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite)
    (args.out/'NATIVE_TESTS.json').write_text(json.dumps(dict(tests_run=result.testsRun,skips=len(result.skipped),
        errors=len(result.errors),failures=len(result.failures),success=result.wasSuccessful()),indent=2)+'\n')
    raise SystemExit(0 if result.wasSuccessful() and not result.skipped else 1)
