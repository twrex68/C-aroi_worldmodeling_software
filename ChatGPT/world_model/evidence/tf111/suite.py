"""Required full local suite on frozen coupled repair source identities."""
import contextlib,json,os,runpy,sys
from world_model.obligations import declared
from world_model.safe_io import file_identity
from world_model.evidence.wa33.common import dispatch


def main(a):
    assert declared.record()['declaration']['no_world_region']
    os.chdir(a.root);base=a.root/'ChatGPT/world_model'
    names=['coupled_landform.py','evidence/cp101/fixtures.py','evidence/cp101/relationships.py',
        'tests/test_coupled_landform.py','obligations/epoch.py','tests/test_registry_epoch.py',
        'terrain_quality.py','lp_production_store.py','profiles/INDEX.json',
        'profiles/worlds/cearoi/rejected_terrain_v1.json','obligations/REGISTRY.json',
        'obligations/records/COUPLED_REGISTRY_APPEND_2026-11-29.json',
        'obligations/records/BOULDER_REGISTRY_APPEND_2026-11-29.json',
        'obligations/records/BOULDER_DETAIL_TARGET_2026-11-29.md',
        'evidence/ar108/boulder.py','evidence/ar108/view.py', 'evidence/tf111/continuous.py','evidence/tf111/growth.py','evidence/tf111/terrain.py','evidence/tf111/build.py','evidence/tf111/export.py','tests/test_native_terrain_growth.py','obligations/records/ACTUAL_TERRAIN_REGISTRY_APPEND_2026-11-29.json']
    before={name:file_identity(base/name) for name in names}
    runner=base/'tools/run_contract_tests_v5.py';sys.argv=[str(runner),'--report',str(a.out/'CONTRACT_TESTS.json')]
    code=0
    with (a.out/'STDOUT.txt').open('w',encoding='utf-8') as out,(a.out/'STDERR.txt').open('w',encoding='utf-8') as err:
        with contextlib.redirect_stdout(out),contextlib.redirect_stderr(err):
            try:runpy.run_path(str(runner),run_name='__main__')
            except SystemExit as exc:code=exc.code or 0
    after={name:file_identity(base/name) for name in names}
    report=json.loads((a.out/'CONTRACT_TESTS.json').read_bytes())
    (a.out/'SOURCE_READBACK.json').write_text(json.dumps(dict(before=before,after=after,unchanged=before==after,
        software_only=True,morphology_acceptance=False),indent=2)+'\n',encoding='utf-8')
    if code or before!=after or not report['passed'] or report['skipped']:
        raise RuntimeError('Required suite or exact scoped source readback failed')
    print('Required local suite passed:',report['tests_run'],'tests, no skips, sources unchanged.')


if __name__=='__main__':dispatch(main)
