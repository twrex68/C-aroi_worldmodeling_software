from pathlib import Path
import sys
R=Path(__file__).resolve().parents[4];O=R/'ChatGPT/world_model/evidence/LP_R04_20261025/feedback_full_tests_r2_20261111/out';O.mkdir();O.with_name('work').mkdir();sys.stdout=(O/'stdout.txt').open('x',buffering=1);sys.stderr=(O/'stderr.txt').open('x',buffering=1)
from world_model.tools.run_contract_tests_v5 import main
raise SystemExit(main(['--report',str(O/'TESTS.json')]))
