from pathlib import Path
import unittest,json,io,sys,time
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025';O=B/'feedback_focused_20261111/out';O.mkdir();O.with_name('work').mkdir()
stream=io.StringIO();start=time.monotonic();suite=unittest.defaultTestLoader.loadTestsFromName('world_model.tests.test_refinement_feedback');result=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite)
doc=dict(passed=result.wasSuccessful(),tests_run=result.testsRun,failures=[(str(a),b) for a,b in result.failures],errors=[(str(a),b) for a,b in result.errors],skipped=[(str(a),b) for a,b in result.skipped],seconds=time.monotonic()-start,output=stream.getvalue());(O/'REPORT.json').write_text(json.dumps(doc,indent=2)+'\n',encoding='utf-8');print(stream.getvalue());sys.exit(not result.wasSuccessful())
