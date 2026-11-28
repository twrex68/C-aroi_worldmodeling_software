"""Check meridional interior ownership against all realized meanders and both divergent outlets."""
import argparse
import os
from pathlib import Path
from world_model.evidence.la33.corridors import main as check
from world_model.obligations import declared
from location import HERE, WHOLE

def run(out):
    declared.require_inside('lp',WHOLE,root=Path(os.environ['CEAROI_ROOT']))
    check(out,HERE/'survey_r1/out/CONTACTS.json')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a,_=p.parse_known_args()
    a.out.mkdir(exist_ok=True,parents=True)
    try:run(a.out)
    except Exception:
        import traceback
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
