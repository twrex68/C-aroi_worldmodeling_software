"""Exercise the actual P7 bay receiver and independently check its dry coastal approach."""
import argparse
import json
import os
from pathlib import Path
import sys
import traceback

import numpy as np
from scipy import ndimage
from cearoi_native_geom_v1 import NativeTransform
from world_model.district_carver import execute
from world_model.lp_basin_corridor import BAY_P7, CorridorUnavailable, SCHEMA
from world_model.lp_district_window import INPUTS, grid_window
from world_model.lp_river_meanders import TRANSFORM
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json, resolve_asset

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'mr27'))
from current_inputs import verify_inputs


def run(args):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    verify_inputs()
    place=load_json(HERE/'places_r1/out/LOOKUP.json')['P7']
    assert any(row['obligation_id']=='OBL-R127-1-P7' for row in place['hits'])
    proof=load_json(HERE/'bay_r1/out/BAY.json')
    bound=file_identity(HERE/'bay_r1/out/BAY.json')['sha256']
    assert bound==BAY_P7[1] and proof['status']=='CONFIRMED_REGIONAL_BAY'
    cases=[]
    def build(p,label):
        request=args.work/(label+'.json')
        request.write_text(json.dumps(p),encoding='utf-8')
        folder=args.out/label
        state=execute(request,data,folder)
        journal=load_json(folder/'journal/commit-000001.json')
        assert state==journal['state'] and state['sources']['regional_bay']['sha256']==bound
        blob=resolve_asset(folder/'journal',journal['blob']['path'])
        assert file_identity(blob)=={k:journal['blob'][k] for k in ('bytes','sha256')}
        with np.load(blob,allow_pickle=False) as f:
            return state,{k:f[k] for k in f.files}
    for i,reach in enumerate(('full_basin','coastal_approach')):
        p=dict(schema=SCHEMA,basin='P7',native_bbox=None,receiver_stage_m=0.,grade_m_per_km=.10,
               side_grade_m_per_km=1.5,reach=reach)
        try:
            state,fields=build(p,f'{i}f')
        except CorridorUnavailable as exc:
            cases.append(dict(reach=reach,status='TERRAIN_OPERATOR_REQUIRED',reason=str(exc)))
            continue
        box=np.array(state['system_bbox'])
        route=fields['raw_route_yx']
        local=tuple((route-box[:2]).T)
        z=fields['drainage_elevation_m']
        finite=np.isfinite(z)
        assert route[-1].tolist()==proof['nearest_native_ocean_yx'] and np.abs(route[-1]-route[-2]).sum()==1
        assert np.all(np.diff(z[local])<0) and z[local][-1]==0. and state['unintended_sinks']==0
        assert fields['receiving_water'][local][-1] and fields['admissible_plain'][local][:-1].all()
        assert state['starts_in_ruled_basin']==bool(fields['source_basin'][local][0])
        if reach=='full_basin':
            assert state['starts_in_ruled_basin']
        # Independent native R124 extent check, including conservative local radius variation.
        partition=resolve_asset(data,INPUTS['partition'][0])
        classes=grid_window(partition,'cls',box)
        tr=NativeTransform.from_json(resolve_asset(data,TRANSFORM))
        dy,dx=tr.mean_step_km(tr.latlon(*route[len(route)//2])[0])
        radii=sorted(set(round(30./step) for step in (dy,dx,float(np.sqrt(dx*dy)))))
        overlaps=[]
        for r in radii:
            fraction=ndimage.uniform_filter(np.isin(classes,[4,5]).astype(float),2*r+1,mode='nearest')
            overlaps.append(int(np.count_nonzero((fraction>=.35)&finite)))
        assert not any(overlaps), 'Coastal approach crosses a ruled mountain interior'
        cuts=[]
        mid=route[len(route)//2]
        for radius,name in ((5,'s'),(12,'l')):
            cut=np.r_[np.maximum(box[:2],mid-radius),np.minimum(box[2:],mid+radius+1)].tolist()
            sub,part=build(dict(p,native_bbox=cut),f'{i}{name}')
            assert sub['native_bbox']==cut and sub['shore_yx']==state['shore_yx']
            roi=np.s_[cut[0]-box[0]:cut[2]-box[0],cut[1]-box[1]:cut[3]-box[1]]
            for k,v in fields.items():
                expected=v[roi] if k in ('drainage_elevation_m','admissible_plain','source_basin','receiving_water') else v
                np.testing.assert_array_equal(part[k],expected,strict=True)
            cuts.append(cut)
        cases.append(dict(reach=reach,status='PASS',starts_in_ruled_basin=state['starts_in_ruled_basin'],
                          upper_yx=route[0].tolist(),shore_yx=route[-1].tolist(),stage_at_sea_m=0.,
                          native_cells=len(route),finite_drainage_cells=int(finite.sum()),
                          length_km=state['length_km'],upstream_trial_height_m=z[local][0],
                          r124_overlap_cells=overlaps,r124_check_radius_px=radii,two_exact_native_windows=cuts))
    (args.out/'P7.json').write_text(json.dumps(dict(basin='P7',regional_bay_receipt_sha256=bound,cases=cases),
                                            indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for k in ('root','work','out'):
        parser.add_argument('--'+k,type=Path,required=True)
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    args.work.mkdir(parents=True,exist_ok=True)
    try:
        run(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
