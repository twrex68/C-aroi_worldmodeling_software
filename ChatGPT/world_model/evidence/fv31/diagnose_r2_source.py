"""Read the previous comparison on its true grid, including its omitted marine and dry areas."""
import argparse,json,os
from pathlib import Path
import numpy as np
import rasterio
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity

HERE=Path(__file__).resolve().parent
EV=HERE.parent
STORE=Path('F:/LP-terrain')
REGION='v3_new_world/modeling/intermediates/rf1/fjord_regions_20260926_v2_lp/lp_fjord_regions.npz'
PREV=EV/'fv30/build_r3/out/BUILD.json'
CHECK=EV/'fv30/check_r4/out/CHECK.json'
def run(out):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    b=load_json(PREV)
    with np.load(STORE/b['paths'][2]) as z,rasterio.open(STORE/b['paths'][1]) as ds:
        old=ds.read();typed=old[0]!=ds.nodata;w=old[1]!=ds.nodata
        coastal=z['native_marine'];hard=z['protected']&typed&(~z['collar']|coastal|z['fresh']|z['foreign_wins'])
        measures=dict(shape=list(w.shape),wet=int(w.sum()),known_dry=int((typed&~w).sum()),
            area_km2=w.size*.0025,open_marine_without_bed=int((coastal&~typed).sum()),
            inland_without_elevation=int((~coastal&~typed).sum()),protected_finite=int(hard.sum()),
            fixed_wet=int((hard&w).sum()),fixed_dry=int((hard&~w).sum()),bounds=list(ds.bounds),
            independent_control=load_json(CHECK)['source_fork_xy'])
    with np.load(root/REGION) as f:measures['regional_fields']=f.files
    (out/'BASELINE.json').write_text(json.dumps(measures,indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a,_=p.parse_known_args()
    a.out.mkdir(parents=True,exist_ok=True)
    try:run(a.out)
    except Exception:
        import traceback
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
