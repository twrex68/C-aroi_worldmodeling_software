"""Required local suite after final safeguards, with unchanged scoped identities."""
import contextlib
import json
import os
import runpy
import sys
from world_model.obligations import declared
from world_model.safe_io import file_identity
from world_model.evidence.wa33.common import dispatch


def main(a):
    assert declared.record()['declaration']['no_world_region']
    os.chdir(a.root)
    base=a.root/'ChatGPT/world_model'
    names=['terrain_quality.py','lp_production_store.py','obligations/epoch.py',
           'evidence/qr91/structural.py','evidence/qr91/structural_mesh.py',
           'tests/test_registry_epoch.py','tests/test_terrain_quality.py','tests/test_structural_specimens.py',
           'profiles/worlds/cearoi/rejected_terrain_v1.json','profiles/INDEX.json']
    before={name:file_identity(base/name) for name in names}
    runner=base/'tools/run_contract_tests_v5.py'
    sys.argv=[str(runner),'--report',str(a.out/'CONTRACT_TESTS.json')]
    code=0
    with (a.out/'STDOUT.txt').open('w',encoding='utf-8') as out, (a.out/'STDERR.txt').open('w',encoding='utf-8') as err:
        with contextlib.redirect_stdout(out),contextlib.redirect_stderr(err):
            try:runpy.run_path(str(runner),run_name='__main__')
            except SystemExit as exc:code=exc.code or 0
    after={name:file_identity(base/name) for name in names}
    report=json.loads((a.out/'CONTRACT_TESTS.json').read_bytes())
    (a.out/'SOURCE_READBACK.json').write_text(json.dumps(dict(before=before,after=after,
        unchanged=before==after,registry=file_identity(base/'obligations/REGISTRY.json'),
        software_only=True,morphology_qualification=False),indent=2)+'\n',encoding='utf-8')
    if code or before!=after or not report['passed'] or report['skipped']:
        raise RuntimeError('Required suite or final identity readback failed')
    print('Final local suite passed:',report['tests_run'],'tests, zero skips, scoped sources unchanged.')


if __name__=='__main__':dispatch(main)
