"""Complete explicitly inventoried test coverage after the traced owner cap.

Retain the incomplete owner as a timeout, never relabel it a successful run.
Only completed, successful exact test IDs from its live log are credited.
"""
from pathlib import Path
import argparse
import hashlib
import io
import json
import re
import sys
import time
import unittest

from world_model.tools.run_contract_tests_v5 import check_dependencies, PACKAGE

R = Path(__file__).resolve().parents[4]
B = R/'ChatGPT/world_model/evidence/LP_R04_20261025'
ap = argparse.ArgumentParser()
ap.add_argument('--out', required=True, type=Path)
args = ap.parse_args()
args.out.mkdir()
sys.stdout = (args.out/'stdout.txt').open('x', buffering=1)
sys.stderr = (args.out/'stderr.txt').open('x', buffering=1)
started = time.perf_counter()
deps = check_dependencies()
assert all(d['available'] for d in deps)
log = B/'unit1_50m_tests_r2_20261111/out/stdout.txt'
raw = log.read_bytes()
text = '\n'.join(raw.decode().splitlines())
assert not re.search(r'\.\.\. (FAIL|ERROR|skipped)', text)
completed = [cls if cls.endswith('.'+method) else cls+'.'+method
             for method, cls in re.findall(r'^(test_\w+) \(([^)]+)\) \.\.\. ok$', text, re.M)]
assert len(completed) == len(set(completed)) == 283


def flatten(suite):
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from flatten(item)
        else:
            yield item


all_tests, sources = [], []
for p in sorted((PACKAGE/'tests').glob('test_*.py')):
    all_tests.extend(flatten(unittest.defaultTestLoader.loadTestsFromName('world_model.tests.'+p.stem)))
    sources.append(dict(path=p.relative_to(PACKAGE).as_posix(), sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
ids = [t.id() for t in all_tests]
assert len(ids) == len(set(ids)) == 309 and set(completed) <= set(ids), (
    len(ids), len(set(ids)), sorted(set(completed)-set(ids))[:3])
pending = [t for t in all_tests if t.id() not in completed]
assert len(pending) == 26
result = unittest.TextTestRunner(stream=sys.stdout, verbosity=2).run(unittest.TestSuite(pending))
passed = result.wasSuccessful() and result.testsRun == 26 and not result.skipped
report = dict(schema='complete-contract-suite-partitioned-v1', passed=passed,
              tests_discovered=309, completed_successfully_in_traced_run=completed,
              traced_log_sha256=hashlib.sha256(raw).hexdigest(),
              remaining_test_ids=[t for t in ids if t not in completed],
              remaining_tests_run=result.testsRun, covered_tests=283+result.testsRun,
              failures=[(str(t), s) for t, s in result.failures], errors=[(str(t), s) for t, s in result.errors],
              skipped=[(str(t), s) for t, s in result.skipped], required_dependencies=deps,
              test_sources=sources, seconds=time.perf_counter()-started,
              single_full_run_passed=False, timed_out_full_run_attempts=2,
              production_acceptance=False)
with (args.out/'TESTS.json').open('x', encoding='utf-8') as f:
    json.dump(report, f, indent=2)
    f.write('\n')
raise SystemExit(0 if passed else 1)
