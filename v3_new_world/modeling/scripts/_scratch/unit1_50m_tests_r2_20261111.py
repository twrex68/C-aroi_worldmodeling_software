"""Trace a bounded retry of the unchanged full suite after an opaque timeout."""
from pathlib import Path
import argparse
import faulthandler
import sys
import unittest

ap = argparse.ArgumentParser()
ap.add_argument('--out', type=Path, required=True)
args = ap.parse_args()
args.out.mkdir()
sys.stdout = (args.out/'stdout.txt').open('x', buffering=1)
sys.stderr = (args.out/'stderr.txt').open('x', buffering=1)
faulthandler.dump_traceback_later(20, repeat=True, file=sys.stderr)
original_runner = unittest.TextTestRunner


class Tee:
    def __init__(self, stream):
        self.stream = stream

    def write(self, value):
        self.stream.write(value)
        sys.stdout.write(value)
        sys.stdout.flush()

    def flush(self):
        self.stream.flush()
        sys.stdout.flush()


def traced_runner(*args, **kwargs):
    kwargs['stream'] = Tee(kwargs['stream'])
    return original_runner(*args, **kwargs)


unittest.TextTestRunner = traced_runner
from world_model.tools.run_contract_tests_v5 import main
try:
    status = main(['--report', str(args.out/'TESTS.json')])
finally:
    faulthandler.cancel_dump_traceback_later()
raise SystemExit(status)
