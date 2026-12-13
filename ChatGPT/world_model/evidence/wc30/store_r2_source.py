"""Reopen all delivered catalogue files and retain any precise failure for diagnosis."""
import argparse,os,sys,traceback
from pathlib import Path
from world_model.obligations import declared
from world_model.safe_io import load_json
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'st28'))
from check import check

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True)
    args,_=p.parse_known_args();args.out.mkdir(parents=True,exist_ok=True)
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    try:check(args.out)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
