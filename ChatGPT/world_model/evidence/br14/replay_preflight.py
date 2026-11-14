"""Retain the exact preflight failure trace; no terrain is constructed."""
import argparse,runpy,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args()
try:
    runpy.run_path(str(Path(__file__).with_name('preflight.py')),run_name='__main__')
except Exception:
    a.out.mkdir(parents=True,exist_ok=True)
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
    raise
