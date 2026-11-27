"""Run receipt, bulk export and geographic advice regressions on disposable data."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path,required=True)
    args, _ = parser.parse_known_args()
    args.out.mkdir(parents=True,exist_ok=True)
    node = shutil.which('node')
    if not node:
        raise SystemExit('Bundled Node runtime is required.')
    page = HERE / 'render_r1/out/LP_BLOCK_REVIEW.html'
    report = {}
    for name, command in [('server', [sys.executable,'-B',str(HERE/'server_test.py'),'-v']),
                          ('editor', [node,str(HERE/'editor_test.cjs'),str(page)]),
                          ('advice', [node,str(HERE/'advice_test.cjs')])]:
        result = subprocess.run(command, cwd=HERE, capture_output=True, text=True,encoding='utf-8',errors='replace',timeout=100)
        report[name] = {'exit':result.returncode, 'stdout':result.stdout.strip(), 'stderr':result.stderr.strip()}
        (args.out/'CHECK.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
        if result.returncode != 0:
            raise RuntimeError(report[name])
    report['served_html_sha256'] = hashlib.sha256(page.read_bytes()).hexdigest()
    report['status'] = 'PASS'
    (args.out/'CHECK.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
