"""Run project contracts after adding native review-block lookup support."""
from pathlib import Path
import argparse
from world_model.tools.run_contract_tests_v5 import main

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,required=True)
    args,_=parser.parse_known_args()
    raise SystemExit(main(['--report',str(args.out/'TESTS.json')]))
