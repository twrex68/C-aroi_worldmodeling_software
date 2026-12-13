"""Focused regressions for native terrain updates and ruling integrity."""
import json,unittest
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared


def main(a):
    assert declared.record()['declaration']['no_world_region']
    suite=unittest.defaultTestLoader.loadTestsFromNames(['world_model.tests.test_native_terrain_growth',
        'world_model.tests.test_registry_epoch','world_model.tests.test_terrain_quality'])
    with (a.out/'TESTS.txt').open('w',encoding='utf-8') as log:
        result=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
    (a.out/'RESULT.json').write_text(json.dumps(dict(tests=result.testsRun,failures=len(result.failures),
        errors=len(result.errors),skips=len(result.skipped),passed=result.wasSuccessful()),indent=2)+'\n',encoding='utf-8')
    if not result.wasSuccessful() or result.skipped:raise RuntimeError('Native terrain regression failure')


if __name__=='__main__':dispatch(main)
