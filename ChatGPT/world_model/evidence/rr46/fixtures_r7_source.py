"""Focused rejection, retry and operator parity checks before the live restoration."""
import unittest
from world_model.evidence.wa33.common import dispatch,write
def main(args):
    suite=unittest.defaultTestLoader.loadTestsFromName('world_model.tests.test_registry_epoch')
    suite.addTests(unittest.defaultTestLoader.loadTestsFromName('world_model.tests.test_evidence_retention'))
    suite.addTests(unittest.defaultTestLoader.loadTestsFromName('world_model.tests.test_obligations_gate.GateIsInTheLauncher'))
    with (args.out/'TEST_OUTPUT.txt').open('w',encoding='utf-8') as stream:
        result=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite)
    write(args.out/'TESTS.json',dict(passed=result.wasSuccessful(),tests=result.testsRun,
        failures=len(result.failures),errors=len(result.errors)))
    assert result.wasSuccessful()
if __name__=='__main__':dispatch(main)
