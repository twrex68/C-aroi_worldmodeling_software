"""Construct adjoining terrain units of unequal size through the district carver."""
import argparse
import json
import os
from pathlib import Path
import traceback
from world_model.district_carver import execute

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for key in ('root','work','out'):
        p.add_argument('--'+key,type=Path,required=True)
    a=p.parse_args()
    a.work.mkdir(parents=True,exist_ok=True)
    a.out.mkdir(parents=True,exist_ok=True)
    try:
        north=a.out.parent.name.startswith('north_')
        profile=dict(schema='district-carver-lp-seaward-plain-v1',frontage_yx=[2349,7130],
                     rows=[-120,0] if north else [0,152],width_cells=181 if north else 81,
                     grid_south_row=152,regional_fall_m_per_km=0.060,seed=20261119)
        request=a.work/'request.json'
        request.write_text(json.dumps(profile,indent=2)+'\n',encoding='utf-8')
        options=(request,Path(os.environ['CEAROI_ROOT']),a.out/'terrain')
        state=execute(*options)
        assert state==execute(*options,resume=True)
        (a.out/'BUILD.json').write_text(json.dumps(state,indent=2)+'\n',encoding='utf-8')
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
