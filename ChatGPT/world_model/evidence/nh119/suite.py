"""Required local suite, retaining exact tested implementation identities."""
import contextlib
import json
import os
import runpy
import sys

from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
from world_model.safe_io import file_identity


def main(a):
    assert declared.record()['declaration']['no_world_region']
    os.chdir(a.root)
    base = a.root/'ChatGPT/world_model'
    names = ['terrain_history.py', 'terrain_structure.py', 'terrain_lateral.py', 'terrain_basins.py',
        'tests/test_terrain_history.py', 'tests/test_terrain_lateral.py', 'tests/test_terrain_basins.py',
        'obligations/REGISTRY.json', 'obligations/REGISTRY.csv', 'obligations/epoch.py']
    before = {name: file_identity(base/name) for name in names}
    runner = base/'tools/run_contract_tests_v5.py'
    sys.argv = [str(runner), '--report', str(a.out/'CONTRACT_TESTS.json')]
    code = 0
    with (a.out/'STDOUT.txt').open('w') as out, (a.out/'STDERR.txt').open('w') as err:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                runpy.run_path(str(runner), run_name='__main__')
            except SystemExit as exc:
                code = exc.code or 0
    after = {name: file_identity(base/name) for name in names}
    report = json.loads((a.out/'CONTRACT_TESTS.json').read_bytes())
    (a.out/'SOURCE_READBACK.json').write_text(json.dumps(dict(before=before, after=after,
        unchanged=before == after, morphology_acceptance=False), indent=2)+'\n')
    if code or before != after or not report['passed'] or report['skipped']:
        raise AssertionError('Required suite/source readback failed')
    print('Required suite passed:', report['tests_run'], 'tests, zero skips.')


if __name__ == '__main__':
    dispatch(main)
