"""Affected software and construction-identity tests, no real terrain build."""
import json
import unittest
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.safe_io import file_identity


def main(a):
    names=['test_lp_waterway','test_north_waterway','test_terrain_quality','test_approved_construction']
    suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName('world_model.tests.'+name) for name in names)
    with (a.out/'TESTS.txt').open('w',encoding='utf-8') as stream:
        result=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite)
    summary=dict(tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),skipped=len(result.skipped),successful=result.wasSuccessful(),modules=names,
                 scope='Manufactured waterway, rejection, checkpoint and source-identity cases. No real LP terrain or powered cargo proof.')
    paths=['lp_waterway.py','lp_north_waterway.py','terrain_quality.py']+['tests/'+name+'.py' for name in names]
    summary['sources']={name:file_identity(a.root/'ChatGPT/world_model'/name) for name in paths}
    (a.out/'TESTS.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary),flush=True)
    if not result.wasSuccessful() or result.skipped:raise SystemExit(1)


if __name__=='__main__':dispatch(main)
