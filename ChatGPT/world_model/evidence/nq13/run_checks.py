"""Use existing validator and v5 suite in the owned process, without nesting."""
import argparse
import contextlib
import json
import os
from pathlib import Path
from world_model.production_readiness import audit_manifest
from world_model.tools.run_contract_tests_v5 import main

ap = argparse.ArgumentParser()
for key in ('root', 'work', 'out'):
    ap.add_argument('--' + key, type=Path, required=True)
a = ap.parse_args()
a.work.mkdir()
a.out.mkdir()
os.environ['NUMBA_CACHE_DIR'] = str(a.work / 'n')
manifest = a.root / 'ChatGPT/world_model/profiles/lp_production_manifest_v6.json'
result = audit_manifest(json.loads(manifest.read_text(encoding='utf-8')), a.root)
(a.out / 'VALIDATOR.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
assert result['manifest_valid'] and not result['production_ready']
with (a.out / 'TEST_LOG.txt').open('w', encoding='utf-8') as log:
    with contextlib.redirect_stdout(log), contextlib.redirect_stderr(log):
        code = main(['--report', str(a.out / 'TESTS.json')])
report = json.loads((a.out / 'TESTS.json').read_text(encoding='utf-8'))
assert report['skipped'] == []
raise SystemExit(code)
