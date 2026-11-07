"""Portable bounded CI entry for existing contracts and production regressions.

REUSE CHECK: run_contract_tests_v3 discovers unittest contracts but snapshots
every historical Python file recursively. Extend its report/discovery method;
CI hashes only discovered test modules and reports skips/platform explicitly.
No terrain generation, remote data download or scientific approval.
"""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import platform
import sys
import time
import unittest

PACKAGE = Path(__file__).resolve().parents[1]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report',type=Path,required=True)
    parser.add_argument('--suite',choices=('all','contracts','terrain'),default='all')
    args=parser.parse_args()
    if args.report.exists():parser.error('Report already exists; preserve prior run evidence')
    started=time.perf_counter();suite=unittest.TestSuite();sources=[]
    loader=unittest.defaultTestLoader
    for path in sorted((PACKAGE/'tests').glob('test_*.py')):
        terrain=path.name=='test_terrain_production.py'
        if args.suite=='contracts' and terrain or args.suite=='terrain' and not terrain:continue
        suite.addTests(loader.loadTestsFromName('world_model.tests.'+path.stem))
        sources.append({'path':path.relative_to(PACKAGE).as_posix(),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
    output=io.StringIO();result=unittest.TextTestRunner(stream=output,verbosity=2).run(suite)
    passed=result.wasSuccessful() and result.testsRun>0
    doc={'schema':'contract-test-report-v4','passed':passed,'tests_run':result.testsRun,
         'failures':[(str(t),r) for t,r in result.failures],'errors':[(str(t),r) for t,r in result.errors],
         'skipped':[(str(t),r) for t,r in result.skipped],'seconds':time.perf_counter()-started,
         'python':sys.version,'platform':platform.platform(),'suite':args.suite,'test_sources':sources,
         'production_acceptance':False,'output':output.getvalue()}
    args.report.parent.mkdir(parents=True,exist_ok=True)
    with args.report.open('x',encoding='utf-8') as f:json.dump(doc,f,indent=2);f.write('\n')
    print(output.getvalue())
    print(json.dumps({k:doc[k] for k in ('passed','tests_run','seconds','suite','production_acceptance')}))
    return 0 if passed else 1


if __name__=='__main__':
    raise SystemExit(main())
