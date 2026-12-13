"""Run the affected admission, launcher, journal adapter and budgeting tests."""
import argparse
from pathlib import Path
import unittest
from world_model.safe_io import write_new_json

MODULES = ('test_dispatch_release','test_frozen_replay_release','test_native_network_producer',
           'test_obligations_gate','test_harness_queue','test_ticket_budget')

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    for name in ('root','work','out'):
        p.add_argument('--'+name,required=True,type=Path)
    args = p.parse_args()
    args.out.mkdir()
    suite = unittest.defaultTestLoader.loadTestsFromNames(['world_model.tests.'+m for m in MODULES])
    with (args.out/'TESTS.txt').open('x',encoding='utf8') as log:
        r = unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
    passed = r.wasSuccessful() and not r.skipped and r.testsRun > 0
    write_new_json(args.out/'RESULT.json',dict(passed=passed, tests=r.testsRun, modules=list(MODULES),
        failures=len(r.failures),errors=len(r.errors),skips=len(r.skipped)))
    raise SystemExit(0 if passed else 1)
