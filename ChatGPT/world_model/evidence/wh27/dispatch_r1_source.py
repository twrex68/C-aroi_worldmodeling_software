"""Independent area readback and actual dispatch at three distinct LP footprint conditions."""
import argparse
import json
import math
import os
from pathlib import Path
import traceback

import numpy as np
from cearoi_native_geom_v1 import NativeTransform
from world_model.district_carver import execute
from world_model.lp_district_window import INPUTS
from world_model.lp_sheet_capacity import district_binding_request
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent


def run(args):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    base=HERE/'measure_r1/out'
    result=load_json(base/'CAPACITY.json')
    windows=load_json(base/'WORK_WINDOWS.json')
    assert len({r['block'] for r in windows['windows']})==len(windows['windows'])==result['dry_work_windows']
    tab={r['block']:r for r in windows['windows']}
    # Recount north/south strips directly from source class values and cell area at each strip centre.
    registration=NativeTransform.from_json(root/'v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918/lp/candidate_transform.json')
    with np.load(root/INPUTS['partition'][0],allow_pickle=False) as f:
        cls, lake_id = f['cls'], f['lake_id']
    dry=(cls>=4)&(lake_id==0)
    heights,width=dry.shape
    latitudes=registration.latlon(np.arange(heights),0)[0]
    rates=registration.cell_area_km2(latitudes)
    delta_rad=math.radians(abs(registration.lat_affine()[1]))
    # Integral-to-centre area ratio for one band between parallels.
    rates *= math.sin(delta_rad/2)/(delta_rad/2)
    total=float(np.einsum('ij,i->',dry,rates))
    assert math.isclose(result['land']['area_km2'],total,rel_tol=1e-10)
    selected=[]
    for address in ('7/54','24/74','69/34'):
        item=tab[address]
        declared.require_inside('lp',item['bbox_yx'],root=root)
        profile=district_binding_request(windows,address)
        key=address.replace('/','_')
        path=args.work/(key+'.json')
        path.write_text(json.dumps(profile),encoding='utf-8')
        out=args.out/key
        state=execute(path,root,out)
        assert state==execute(path,root,out,resume=True)
        commit=load_json(out/'journal/commit-000001.json')
        with np.load(out/'journal'/commit['blob']['path'],allow_pickle=False) as f:
            a,b,c,d=item['bbox_yx']
            np.testing.assert_array_equal(f['land'],dry[a:c,b:d])
            assert np.count_nonzero(f['land'])==item['native_land_cells']
        selected.append(dict(block=address,instance=item['instance'],dry_native_cells=item['native_land_cells'],
                             area_km2=item['land_km2'],height_cells_generated=0,resume_identical=True))
    data=dict(status='PASS',dry_km2_independent=total,window_count=len(windows['windows']),
              published_inputs=file_identity(base/'WORK_WINDOWS.json'),bindings=selected)
    (args.out/'DISPATCH.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for name in ('root','work','out'):
        parser.add_argument('--'+name,type=Path,required=True)
    args=parser.parse_args()
    for path in (args.work,args.out):
        path.mkdir(parents=True,exist_ok=True)
    try:
        run(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
