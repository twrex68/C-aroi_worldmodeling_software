"""Reproduce the omitted binding, then check the repaired scoped route in-process."""
import argparse,hashlib,io,json,traceback,unittest
from pathlib import Path
from unittest.mock import patch
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
try:
    import world_model.district_carver as adapter
    import world_model.tests.test_scoped_requested_execution as cases
    helper='v3_new_world/modeling/scripts/l3_plains_stage_v141.py'
    old=tuple(v for v in adapter.REAL_BOUNDED_CODE_PATHS if v!=helper)
    log=io.StringIO()
    with patch.object(adapter,'REAL_BOUNDED_CODE_PATHS',old),patch.object(cases,'REAL_BOUNDED_CODE_PATHS',old):
        before=unittest.TextTestRunner(stream=log,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName(
            'ScopedRequestedExecutionTests.test_real_v2_stored_fields_resume_custody_and_full_size_hold',cases))
    assert not before.wasSuccessful() and len(before.errors)==1 and 'changed helper reached constructor' in before.errors[0][1],log.getvalue()
    (a.out/'ORIGINAL_DEFECT.txt').write_text(log.getvalue(),encoding='utf-8')
    log=io.StringIO()
    after=unittest.TextTestRunner(stream=log,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(cases))
    (a.out/'FOCUSED_TESTS.txt').write_text(log.getvalue(),encoding='utf-8')
    report=dict(passed=after.wasSuccessful() and not after.skipped,tests_run=after.testsRun,skips=after.skipped,
        errors=len(after.errors),failures=len(after.failures),original_defect_reproduced=True,
        original_defect='Omitted helper identity allows a changed helper to reach the constructor.',full_suite=False,
        code={rel:hashlib.sha256((a.root/rel).read_bytes()).hexdigest() for rel in
            ('ChatGPT/world_model/district_carver.py','ChatGPT/world_model/tests/test_scoped_requested_execution.py',helper)})
    (a.out/'FOCUSED.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    assert report['passed'],log.getvalue()
except BaseException:
    (a.out/'ERROR.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
