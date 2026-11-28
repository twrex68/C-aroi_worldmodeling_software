"""Reconcile independent north- and south-facing terrain releases and cross-face continuity."""
import argparse
import os
from pathlib import Path
from world_model.evidence.la33.verify import main as reconcile
from world_model.obligations import declared
from location import HERE,WHOLE

def main(work,out):
    declared.require_inside('lp',WHOLE,root=Path(os.environ['CEAROI_ROOT']))
    reconcile(work,out,round_dir=HERE,group_name='ln33')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('work','out'):p.add_argument('--'+k,type=Path,required=True)
    a,_=p.parse_known_args();a.out.mkdir(exist_ok=True,parents=True)
    try:main(a.work,a.out)
    except Exception:
        import traceback
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
