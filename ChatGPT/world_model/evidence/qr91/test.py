"""Owned recovery safeguard regression tests, analytical files only."""
import contextlib
import json
import unittest
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch


def main(a):
    assert declared.record()['declaration']['no_world_region']
    names=['test_registry_epoch','test_terrain_quality','test_lp_production_store']
    suite=unittest.defaultTestLoader.loadTestsFromNames(['world_model.tests.'+n for n in names])
    with (a.out/'TESTS.txt').open('w',encoding='utf-8') as log:
        result=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
    (a.out/'RESULT.json').write_text(json.dumps(dict(tests=result.testsRun,
        errors=len(result.errors),failures=len(result.failures),skips=len(result.skipped),
        passed=result.wasSuccessful()),indent=2)+'\n',encoding='utf-8')
    if not result.wasSuccessful() or result.skipped:
        raise RuntimeError('Recovery safeguard tests failed; see TESTS.txt')
    print('Recovery safeguard tests passed:',result.testsRun)


if __name__=='__main__':dispatch(main)
