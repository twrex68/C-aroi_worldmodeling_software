"""Capture the real v145 temporary adapter result before the status repair.

REUSE CHECK: the installed bounded L2 adapter test already creates a small
controlled component, invokes the actual kernel and checks publication/resume.
Observe its result without changing production code or duplicating its setup.
"""
import argparse,contextlib,hashlib,json,traceback,unittest
from pathlib import Path
from unittest.mock import patch
p=argparse.ArgumentParser()
for key in ('root','work','out'):p.add_argument('--'+key,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
try:
    import world_model.district_carver as carver
    source=Path(carver.__file__);before=hashlib.sha256(source.read_bytes()).hexdigest()
    original=carver.execute;observed=[]
    def capture(*args,**kwargs):
        result=original(*args,**kwargs)
        observed.append(dict(status=result['status'],all_reference_ranges_met=result['all_reference_ranges_met'],
            comparisons=result['reference_comparisons'],component_drainage_pass=result['generation']['component_drainage_pass'],
            scientific_acceptance=result['scientific_acceptance']))
        return result
    suite=unittest.defaultTestLoader.loadTestsFromName('world_model.tests.test_bounded_l2_selection.BoundedL2SelectionTests.test_explicit_adapter_publication_resume_and_recipe_custody')
    with (a.out/'TEST_LOG.txt').open('x',encoding='utf-8') as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log),patch.object(carver,'execute',side_effect=capture):
        result=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
    assert result.wasSuccessful() and not result.skipped and observed
    first=observed[0]
    reproduced=first['component_drainage_pass'] and not first['all_reference_ranges_met'] and first['status']=='COMPUTED_UNREVIEWED'
    report=dict(passed=bool(reproduced),defect_reproduced=bool(reproduced),tests_run=result.testsRun,
        source_sha256=before,observed=observed,real_terrain_attempt=False,
        invariant='A computed field outside the recorded reference ranges must carry an explicit held morphology status while retaining its data.')
    (a.out/'REPRODUCTION.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    assert hashlib.sha256(source.read_bytes()).hexdigest()==before and reproduced
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
