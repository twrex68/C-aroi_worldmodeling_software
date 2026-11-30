"""Run source-preservation regressions and the required local contract suite."""
import contextlib,json,os,runpy,sys,unittest
from world_model.obligations import declared
from world_model.safe_io import file_identity
from world_model.evidence.wa33.common import dispatch

def main(a):
    assert declared.record()['declaration']['no_world_region']
    os.chdir(a.root);base=a.root/'ChatGPT/world_model'
    names=['approved_construction.py','approved_constructions/lp_f3_v5.json','tests/test_approved_construction.py',
        'terrain_quality.py','tests/test_terrain_quality.py','obligations/epoch.py','obligations/REGISTRY.json','obligations/REGISTRY.csv']
    before={name:file_identity(base/name) for name in names}
    with (a.out/'FOCUSED.txt').open('w',encoding='utf-8') as out:
        suite=unittest.defaultTestLoader.loadTestsFromNames(['world_model.tests.test_approved_construction','world_model.tests.test_registry_epoch'])
        result=unittest.TextTestRunner(stream=out,verbosity=2).run(suite)
    if not result.wasSuccessful() or result.skipped:raise RuntimeError('Preservation/registry regression failed')
    runner=base/'tools/run_contract_tests_v5.py';sys.argv=[str(runner),'--report',str(a.out/'CONTRACT_TESTS.json')]
    code=0
    with (a.out/'STDOUT.txt').open('w',encoding='utf-8') as out,(a.out/'STDERR.txt').open('w',encoding='utf-8') as err:
        with contextlib.redirect_stdout(out),contextlib.redirect_stderr(err):
            try:runpy.run_path(str(runner),run_name='__main__')
            except SystemExit as exc:code=exc.code or 0
    after={name:file_identity(base/name) for name in names}
    report=json.loads((a.out/'CONTRACT_TESTS.json').read_bytes())
    (a.out/'SOURCE_READBACK.json').write_text(json.dumps(dict(before=before,after=after,unchanged=before==after,
        software_only=True,new_morphology_accepted=False),indent=2)+'\n')
    if code or before!=after or not report['passed'] or report['skipped']:
        raise RuntimeError('Required suite or scoped source readback failed')
    print('Required local suite passed:',report['tests_run'],'tests, zero skips; sources unchanged.')

if __name__=='__main__':dispatch(main)
