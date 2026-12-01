"""Focused compatibility and source-preservation checks; no terrain build."""
import contextlib
import io
import json
import unittest
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared, epoch
from world_model.safe_io import file_identity


def main(a):
    assert declared.record()['declaration']['no_world_region']
    paths = ['ChatGPT/world_model/obligations/epoch.py',
             'ChatGPT/world_model/tests/test_registry_epoch.py',
             'ChatGPT/world_model/obligations/REGISTRY.json',
             'ChatGPT/world_model/obligations/records/AUDIT_CONTINUATION_REGISTRY_APPEND_2026-11-30.json']
    modules = ('test_registry_epoch', 'test_terrain_history', 'test_terrain_basins', 'test_terrain_lateral')
    paths += ['ChatGPT/world_model/'+name+'.py'
              for name in ('terrain_history', 'terrain_basins', 'terrain_lateral')]
    paths += ['ChatGPT/world_model/tests/'+name+'.py' for name in modules[1:]]
    before = {p: file_identity(a.root/p) for p in paths}
    stream = io.StringIO()
    suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName('world_model.tests.'+name)
                               for name in modules)
    with contextlib.redirect_stdout(stream), contextlib.redirect_stderr(stream):
        result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    (a.out/'TESTS.txt').write_text(stream.getvalue(), encoding='utf-8')
    if not result.wasSuccessful() or result.skipped:
        raise AssertionError('Focused checks failed; see TESTS.txt')
    bridge = epoch.bridge()
    assert before == {p: file_identity(a.root/p) for p in paths}
    assert bridge['current_registry_sha256'] == before[paths[2]]['sha256']
    (a.out/'CHECK.json').write_text(json.dumps(dict(passed=True, tests=result.testsRun,
        skipped=0, identities=before, current_registry_sha256=bridge['current_registry_sha256'],
        terrain_acceptance=False), indent=2)+'\n', encoding='utf-8')
    print('Registry and native source-preservation checks passed:', result.testsRun)


if __name__ == '__main__':
    dispatch(main)
