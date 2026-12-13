"""Check native review-block resolution before using it for terrain lookups."""
import unittest
from pathlib import Path
from world_model.evidence.wa33.common import dispatch,write

def main(args):
    suite=unittest.defaultTestLoader.loadTestsFromName('world_model.tests.test_obligations_registry.BlockPlaceParsing')
    suite.addTests(unittest.defaultTestLoader.loadTestsFromName('world_model.tests.test_evidence_retention'))
    with (args.out/'TEST_OUTPUT.txt').open('w',encoding='utf-8') as output:
        result=unittest.TextTestRunner(stream=output,verbosity=2).run(suite)
    write(args.out/'TESTS.json',dict(tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),
         passed=result.wasSuccessful()))
    if not result.wasSuccessful():raise AssertionError('Native review-block parsing failed')

if __name__=='__main__':dispatch(main)
