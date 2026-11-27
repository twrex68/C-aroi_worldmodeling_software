"""Build and independently check geographically anchored divergent lake terrain."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
import traceback

import numpy as np
from world_model.district_carver import execute
from world_model.obligations import declared
from world_model.completion import canonical_bytes

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'mr27'))
from current_inputs import NET,verify_inputs


def load(path):
    return json.loads(path.read_bytes())


def run(args):
    data=Path(os.environ['CEAROI_ROOT'])
    sheets={'lp':('MEGA_RIVERS.json',7572),'arisca_ulthwain':('ARISCA_ULTHWAIN.json',4722)}
    for sheet,(_,height) in sheets.items():
        declared.require_inside(sheet,[0,0,height,8192],root=data)
    manifest=verify_inputs()
    rows=[]
    diagnose=args.out.parent.name.startswith('divdiag_')
    gentle=args.out.parent.name.startswith('divlow_')
    side_grade,upland_grade=(.0025,.0005) if gentle else (.012,.004)
    def build(profile,label):
        request=args.work/(label+'.json')
        request.write_text(json.dumps(profile),encoding='utf-8')
        folder=args.out/label
        state=execute(request,data,folder)
        record=load(folder/'journal/commit-000001.json')
        assert record['state']==state and sha256(canonical_bytes(state)).hexdigest()==record['signature']
        asset=folder/'journal'/record['blob']['path']
        assert sha256(asset.read_bytes()).hexdigest()==record['blob']['sha256']
        with np.load(asset,allow_pickle=False) as f:
            return state,{k:f[k] for k in f.files}
    for i,(sheet,(name,_)) in enumerate(sheets.items()):
        graph_file=NET/name
        rel=graph_file.relative_to(args.root).as_posix()
        identity=manifest['files'][rel]
        graph=load(graph_file)
        assert graph['divergent_lakes']
        for ci,case in enumerate(graph['divergent_lakes']):
            for k,head in enumerate((35.,105.)):
                profile=dict(schema='district-carver-lake-divergence-v1',sheet=sheet,
                    network=dict(path=rel,sha256=identity),water_body=case['water_body'],
                    lake_stage_m=head,stage_basis='engineering_trial',channel_depth_m=2.,
                    valley_side_grade=side_grade,upland_grade=upland_grade,native_bbox=None)
                tag=f'd{i}{ci}{k}'
                if diagnose:
                    from world_model import lake_divergence as module
                    from cearoi_native_geom_v1 import NativeTransform
                    from cearoi_metric_v1 import gc_km
                    lines=module.branches(graph,case['water_body'])
                    box=module.native_box(lines,graph['native_shape'])
                    land,_,_=module.land_footprint(sheet,data,graph,box)
                    tr=NativeTransform.from_json(data/f'v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918/{sheet}/candidate_transform.json')
                    def distance(a,b):
                        return 1000*gc_km(*tr.latlon(*a.T),*tr.latlon(*b.T))
                    fields=module.grade_terrain(lines,land,box,distance,head,2.,side_grade,upland_grade)
                    report=module.drainage(fields,box,distance,diagnose=True)
                    rows.append(dict(sheet=sheet,lake=case['water_body'],head=head,**report))
                    (args.out/'DIVIDE_DIAGNOSIS.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
                    continue
                state,full=build(profile,tag)
                box=state['native_bbox']
                y,x=np.nonzero(full['raised_divide'])
                selected=len(y)//2
                mid=np.array([y[selected],x[selected]])+box[:2]
                small=np.r_[np.maximum(mid-6,box[:2]),np.minimum(mid+7,box[2:])].tolist()
                _,part=build(dict(profile,native_bbox=small),tag+'w')
                cut=np.s_[small[0]-box[0]:small[2]-box[0],small[1]-box[1]:small[3]-box[1]]
                for field in ('surface_m','eligible_land','catchment','raised_divide','channel_id'):
                    np.testing.assert_array_equal(part[field],full[field][cut],strict=True)
                check_routes=[]
                for code,outlet in enumerate(case['outlets'],1):
                    path=full[f'outlet_{code}']
                    contact=state['native_shore_contacts'][code-1]
                    assert contact['lake_witness_yx']==outlet['lake_port_native_yx']
                    assert contact['sea_witness_yx']==outlet['sea_port_native_yx']
                    np.testing.assert_array_equal(path[[0,-1],:2],[contact['lake_shore_yx'],contact['sea_shore_yx']])
                    np.testing.assert_array_equal(path[[0,-1],3],[head,0.])
                    np.testing.assert_array_equal(path[:,3]-2.,path[:,4])
                    index=tuple((path[:,:2].astype(int)-box[:2]).T)
                    np.testing.assert_array_equal(full['surface_m'][index],path[:,4])
                    assert (full['catchment'][index]==code).all()
                    gradient=-np.diff(path[:,3])/np.diff(path[:,2])
                    assert np.all(gradient>0) and (full['raised_divide']&(full['catchment']==code)).any()
                    check_routes.append(dict(source=outlet['lake_node'],mouth=outlet['sea_node'],contacts=contact,
                            native_cells=len(path),length_km=float(path[-1,2]/1000),
                            grade_m_per_km=float(gradient.mean()*1000)))
                z=full['surface_m']
                eligible=full['eligible_land']
                assert np.all(np.isnan(z[~eligible&(full['channel_id']==0)]))
                assert np.all(z[full['raised_divide']]>head-2.)
                rows.append(dict(sheet=sheet,lake=case['water_body'],lake_stage_trial_m=head,
                    sea_stage_m=0.,outer_box=box,nested_box=small,finite_terrain_cells=int(np.isfinite(z).sum()),
                    nested_exact=True,routes=check_routes,ground_context=state['ground_context'],
                    production_height_application=state['production_height_application'],**state['raw_drainage']))
    result=dict(cases=rows,trial_bed_depth_m=2.,trial_valley_side_grade=side_grade,trial_upland_grade=upland_grade,
        status='Terrain profiles and native panels at two trial lake levels. Numeric grades, intervening relief, '
               'and the loaded physical lake stages require a production terrain fit. Shore witness elevations '
               'are boundary conditions; no existing lake-bed or ocean raster is modified.')
    if gentle:
        baseline=HERE.parent/'mr27/divides_r3/out/DIVIDE_CHECK.json'
        before=load(baseline)
        comparison=[]
        for old,new in zip(before['cases'],rows,strict=True):
            assert old['sheet']==new['sheet'] and old['lake_stage_trial_m']==new['lake_stage_trial_m']
            assert old['routes']==new['routes'] and old['ground_context']==new['ground_context']
            early=old['maximum_divide_above_common_lake_stage_m']
            later=new['maximum_divide_above_common_lake_stage_m']
            assert 0<later<early and new['unintended_sinks']==0 and new['nested_exact']
            comparison.append(dict(sheet=new['sheet'],lake_stage_trial_m=new['lake_stage_trial_m'],
                preceding_maximum_crest_above_lake_m=early,lower_grade_maximum_crest_above_lake_m=later,
                same_outlet_curves_and_shore_contacts=True))
        result.update(previous_sha256=sha256(baseline.read_bytes()).hexdigest(),comparison=comparison)
    (args.out/'DIVIDE_CHECK.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ('root','work','out'):
        parser.add_argument('--'+key,type=Path,required=True)
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    try:
        run(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
