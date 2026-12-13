"""Run discriminating numerical and provenance checks before terrain probes."""
import json,unittest
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch


def main(a):
    assert declared.record()['declaration']['no_world_region']
    names=['world_model.tests.test_coupled_landform','world_model.tests.test_registry_epoch','world_model.tests.test_terrain_quality']
    suite=unittest.defaultTestLoader.loadTestsFromNames(names)
    with (a.out/'TESTS.txt').open('w',encoding='utf-8') as log:
        result=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
    (a.out/'RESULT.json').write_text(json.dumps(dict(tests=result.testsRun,failures=len(result.failures),
        errors=len(result.errors),skips=len(result.skipped),passed=result.wasSuccessful()),indent=2)+'\n',encoding='utf-8')
    if not result.wasSuccessful() or result.skipped:raise RuntimeError('Coupled math or current-registry proof failed')
    print('Coupled analytical and current-registry checks passed:',result.testsRun)


if __name__=='__main__':dispatch(main)
