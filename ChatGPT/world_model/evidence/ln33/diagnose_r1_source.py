"""Profile the adjacent westward construction on the three real parcels which exceeded normal runtime."""
import argparse
import faulthandler
import os
from pathlib import Path
import sys
import time
from world_model.obligations import declared
from world_model.safe_io import load_json

ROUND=Path(__file__).resolve().parent
WEST=ROUND.parent/'la33'

def main(work,out):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    sys.path.insert(0,str(WEST))
    from carve import carve_task
    from location import POLICY,write
    store=Path(load_json(POLICY)['destination'])
    plan=load_json(WEST/'survey_r1/out/CONTACTS.json')['contacts']
    names=['front-W-1393-2968-2971','front-W-3421-5930-5933','front-W-5778-5009-5012']
    work.mkdir(exist_ok=True,parents=True)
    for name in names:
        site=next(v for v in plan if v['id']==name)
        declared.require_inside('lp',site['owner'],root=root)
        start=time.monotonic()
        with (out/(name+'.txt')).open('w',encoding='utf-8') as log:
            faulthandler.dump_traceback_later(7,repeat=True,file=log)
            try:
                result=carve_task((site,work,store))
            finally:
                faulthandler.cancel_dump_traceback_later()
        write(out/(name+'.json'),dict(seconds=time.monotonic()-start,result=result))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for v in ('work','out'):p.add_argument('--'+v,type=Path,required=True)
    a,_=p.parse_known_args();a.out.mkdir(exist_ok=True,parents=True)
    try:main(a.work,a.out)
    except Exception:
        import traceback
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
