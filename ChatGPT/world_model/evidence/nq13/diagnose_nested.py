"""Reproduce the failing test launch depth, with the same four-second gate."""
import argparse
from pathlib import Path
import subprocess
import sys

ap = argparse.ArgumentParser()
for key in ('root', 'work', 'out'):
    ap.add_argument('--' + key, type=Path, required=True)
a = ap.parse_args()
a.work.mkdir()
a.out.mkdir()
with (a.out / 'LAUNCH_LOG.txt').open('w', encoding='utf-8') as log:
    result = subprocess.run([sys.executable, '-B', str(Path(__file__).with_name('diagnose_nested_leaf.py')),
                             '--root', str(a.root), '--work', str(a.work), '--out', str(a.out)],
                            stdout=log, stderr=subprocess.STDOUT)
raise SystemExit(result.returncode)
