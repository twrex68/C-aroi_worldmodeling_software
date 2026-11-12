"""Build the scoped producer successor and run the required local suite."""
from pathlib import Path
import argparse
import runpy
import sys

R = Path(__file__).resolve().parents[4]
ap = argparse.ArgumentParser()
ap.add_argument('--out', type=Path, required=True)
args = ap.parse_args()
args.out.mkdir()
sys.stdout = (args.out/'stdout.txt').open('x', buffering=1)
sys.stderr = (args.out/'stderr.txt').open('x', buffering=1)
runpy.run_path(str(R/'v3_new_world/modeling/scripts/_s12_patchers/make_plains_stage_v128.py'))
from world_model.tools.run_contract_tests_v5 import main
raise SystemExit(main(['--report', str(args.out/'TESTS.json')]))
