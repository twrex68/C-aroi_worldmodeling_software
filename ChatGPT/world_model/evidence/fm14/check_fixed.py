"""Validate the repair after the retained reproduction; no repeated baseline run."""
import argparse,hashlib,io,json,traceback,unittest
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
try:
    import world_model.tests.test_scoped_requested_execution as cases
    prior=a.root/'ChatGPT/world_model/evidence/fm14/focused_r1/out/ERROR.txt'
    assert 'AssertionError: changed helper reached constructor' in prior.read_text(encoding='utf-8')
    log=io.StringIO()
    result=unittest.TextTestRunner(stream=log,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(cases))
    (a.out/'FOCUSED_TESTS.txt').write_text(log.getvalue(),encoding='utf-8')
    report=dict(passed=result.wasSuccessful() and not result.skipped,tests_run=result.testsRun,skips=result.skipped,
        errors=len(result.errors),failures=len(result.failures),original_defect_reproduced=True,full_suite=False,
        prior_diagnostic_failure='Expected assertion recorded as unittest failure, not error; prior wrapper classified it incorrectly.',
        prior_evidence_sha256=hashlib.sha256(prior.read_bytes()).hexdigest(),
        code={rel:hashlib.sha256((a.root/rel).read_bytes()).hexdigest() for rel in
            ('ChatGPT/world_model/district_carver.py','ChatGPT/world_model/tests/test_scoped_requested_execution.py',
             'v3_new_world/modeling/scripts/l3_plains_stage_v141.py')})
    (a.out/'FOCUSED.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    assert report['passed'],log.getvalue()
except BaseException:
    (a.out/'ERROR.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
