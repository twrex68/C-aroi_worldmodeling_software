"""Audit registry integrity tests; no world cells are read or generated."""
import argparse
import json
from pathlib import Path
import sys
import unittest


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',required=True)
    parser.add_argument('--work',required=True)
    parser.add_argument('--out',required=True)
    args=parser.parse_args()
    root=Path(args.root)
    sys.path.insert(0,str(root/'ChatGPT'))
    out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
    suite=unittest.defaultTestLoader.loadTestsFromName('world_model.tests.test_registry_epoch')
    with (out/'CEAROI_PHYS_LOG_registry-tests_v1.txt').open('w',encoding='utf-8') as stream:
        result=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite)
    summary=dict(tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),
                 skipped=len(result.skipped),successful=result.wasSuccessful(),
                 scope='registry identity and source validation; no real-world cells')
    (out/'CEAROI_PHYS_LOG_registry-tests_v1.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(summary))
    if not result.wasSuccessful() or result.skipped:raise SystemExit(1)


if __name__=='__main__':
    main()
