"""Reproduce the actual real-run guard failure on the new small analytical fixture."""
import argparse,io,json,traceback,unittest
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
try:
    import world_model.tests.test_scoped_requested_execution as cases
    log=io.StringIO()
    result=unittest.TextTestRunner(stream=log,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName(
        'ScopedRequestedExecutionTests.test_explicit_scope_reaches_final_witness_validation',cases))
    (a.out/'REPRODUCTION.txt').write_text(log.getvalue(),encoding='utf-8')
    assert len(result.errors)==1 and 'Witness construction is limited to float32 component fixtures' in result.errors[0][1]
    (a.out/'REPRODUCTION.json').write_text(json.dumps(dict(reproduced=True,fixture_cells=513*512,
        failure='Witness construction is limited to float32 component fixtures',production_code_changed=False,
        real_candidate_retried=False),indent=2)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'ERROR.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
