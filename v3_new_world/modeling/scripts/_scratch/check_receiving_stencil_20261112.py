"""Bounded focused receipt, reusing the project unittest discovery."""
from pathlib import Path
import argparse,hashlib,io,json,unittest
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();a.out.mkdir(exist_ok=False)
suite=unittest.defaultTestLoader.loadTestsFromName('world_model.tests.test_receiving_stencil_scaling')
suite.addTests(unittest.defaultTestLoader.loadTestsFromName('world_model.tests.test_checkpoint_file'))
suite.addTests(unittest.defaultTestLoader.loadTestsFromName('world_model.tests.test_metric_initialization.MetricInitializationTests.test_metric_adapter_checkpoint_and_real_control_refusal'))
stream=io.StringIO();result=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite)
root=Path(__file__).resolve().parents[4];source=root/'ChatGPT/world_model/tests/test_receiving_stencil_scaling.py'
report=dict(passed=result.wasSuccessful(),tests=result.testsRun,skips=len(result.skipped),output=stream.getvalue(),test_sha256=hashlib.sha256(source.read_bytes()).hexdigest())
(a.out/'TESTS.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print(stream.getvalue());raise SystemExit(0 if report['passed'] and not report['skips'] else 1)
