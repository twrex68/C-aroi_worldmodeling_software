"""Portable contract entry with required solver imports checked before discovery.

REUSE CHECK: extend run_contract_tests_v4 discovery and reporting. Its successful
unittest result admitted missing-solver skips; v5 requires the real import in
every environment. Platform skips remain visible and are not dependency failures.
No terrain generation, remote data download or scientific approval.
"""
import argparse
import hashlib
import importlib
import io
import json
from pathlib import Path
import platform
import sys
import time
import unittest

PACKAGE = Path(__file__).resolve().parents[1]
REQUIRED_DEPENDENCIES = ('clarabel',)


def check_dependencies():
    checks = []
    for name in REQUIRED_DEPENDENCIES:
        try:
            module = importlib.import_module(name)
            checks.append(dict(name=name, available=True,
                               version=getattr(module, '__version__', None),
                               path=getattr(module, '__file__', None)))
        except Exception as exc:
            checks.append(dict(name=name, available=False,
                               error=f'{type(exc).__name__}: {exc}'))
    return checks


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report',type=Path,required=True)
    parser.add_argument('--suite',choices=('all','contracts','terrain'),default='all')
    args=parser.parse_args(argv)
    if args.report.exists():parser.error('Report already exists; preserve prior run evidence')
    started=time.perf_counter();suite=unittest.TestSuite();sources=[]
    dependencies=check_dependencies();dependencies_available=all(d['available'] for d in dependencies)
    output=io.StringIO()
    if dependencies_available:
        loader=unittest.defaultTestLoader
        for path in sorted((PACKAGE/'tests').glob('test_*.py')):
            terrain=path.name=='test_terrain_production.py'
            if args.suite=='contracts' and terrain or args.suite=='terrain' and not terrain:continue
            suite.addTests(loader.loadTestsFromName('world_model.tests.'+path.stem))
            sources.append({'path':path.relative_to(PACKAGE).as_posix(),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
        result=unittest.TextTestRunner(stream=output,verbosity=2).run(suite)
    else:
        result=unittest.TestResult()
        for row in dependencies:
            if not row['available']:output.write(f"Required dependency unavailable: {row['name']}: {row['error']}\n")
        output.write('Use the project .venv with requirements-local.txt installed. No tests were run.\n')
    passed=dependencies_available and result.wasSuccessful() and result.testsRun>0
    doc={'schema':'contract-test-report-v5','passed':passed,'tests_run':result.testsRun,
         'required_dependencies':dependencies,'dependency_preflight_passed':dependencies_available,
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
