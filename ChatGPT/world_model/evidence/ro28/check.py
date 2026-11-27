"""Independent checks of regional geometry, mean, marine datum and both outlet grades."""
import argparse
import json
import os
from pathlib import Path
import traceback

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from cearoi_metric_v1 import RADIUS_KM,gc_km
from cearoi_native_geom_v1 import NativeTransform
from world_model.lp_district_window import INPUTS,grid_window
from world_model.lp_river_meanders import TRANSFORM,TRANSFORM_SHA
from world_model.lp_terrain_bindings import checked_sha
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
EV=HERE.parent
FIELD='6d433b9ce234a54bfda286a73527f136216d8907acffec1287b02d7b0af505cd'
STAGE='d4cc08181eedfa9d92a8fff0e02912e4ef5800020388e640ddd972c06f3506c8'
NETWORK='41b6a43b8ee2406a4c26d2304016d3af09c159feb701ae362856d2fe158aaf16'


def xyz(p,l):
    p,l=np.radians(p),np.radians(l)
    return np.stack([np.cos(p)*np.cos(l),np.cos(p)*np.sin(l),np.sin(p)],axis=-1)


def run(out):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    ref=HERE/'region_r1/out'
    checked_sha(ref/'REGIONAL_BASE.npz',FIELD)
    checked_sha(ref/'REGIONAL_STAGE.json',STAGE)
    doc=load_json(ref/'REGIONAL_STAGE.json')
    tr=NativeTransform.from_json(data/TRANSFORM)
    checked_sha(data/TRANSFORM,TRANSFORM_SHA)
    part=data/INPUTS['partition'][0]
    checked_sha(part,INPUTS['partition'][1])
    with np.load(ref/'REGIONAL_BASE.npz') as f:
        yx=f['ring_yx']
        area=f['ring_area_km2']
        a,b,c,d=map(int,f['native_bbox_yx'])
        z=f['regional_ground_m']
        ring=(yx[:,0]-a,yx[:,1]-b)
        dsea=f['marine_distance_km'][ring]
        reg=f['ring_terrain_m']
        raw=f['ring_before_shore_m']
        blocks=f['district']
        assert np.array_equal(raw,reg) and np.all(f['shore_adjustment_m'][ring]==0)
        assert np.allclose(reg,z[ring],rtol=0,atol=.00012)
        coarse=f['interior_target_m']
        rough=f['rough_rise_m']
    cls=grid_window(part,'cls',[a,b,c,d])
    lid=grid_window(part,'lake_id',[a,b,c,d])
    dry=(cls>=4)&(lid==0)
    assert np.array_equal(np.isfinite(z),dry)
    assert np.all(cls[ring]==12)
    lake_labels,_=ndimage.label((cls==2)&(lid==2))
    lake=lake_labels==lake_labels[2034-a,6408-b]
    assert int(lake.sum())==55428 and lake[2291-a,6654-b]
    immediate=np.logical_and(ndimage.binary_dilation(lake),dry)
    target=ndimage.binary_dilation(lake,structure=np.ones((3,3),bool),iterations=12)&(cls==12)&(lid==0)
    assert np.array_equal(np.argwhere(target)+[a,b],yx)
    assert np.isin(blocks[ring],[13,17]).all()
    lat,lon=tr.latlon(*yx.T)
    native_area=tr.cell_area_km2(lat)
    np.testing.assert_allclose(native_area,area,rtol=1.e-12)
    stage=float(np.dot(reg,native_area)/native_area.sum()-35.)
    assert np.isclose(stage,doc['lake_stage_m'],rtol=0,atol=1.e-9)
    assert np.nanmin(z[immediate]-stage)>2
    # Find coast faces in a separate search centered on the lake and include all native marine.
    # This is independent of the regional worker's connected-mouth component search.
    box=[900,5200,3350,8150]
    oc=grid_window(part,'cls',box)
    wi=grid_window(part,'lake_id',box)
    water=(oc<=1)&(wi==0)
    land=(oc>=4)&(wi==0)
    faces=[]
    for dy,dx in [(1,0),(0,1)]:
        crop=(slice(0,oc.shape[0]-dy),slice(0,oc.shape[1]-dx))
        yy,xx=np.where((water[crop]&land[dy:,dx:])|(land[crop]&water[dy:,dx:]))
        faces.append(np.stack([box[0]+yy+dy*.5,box[1]+xx+dx*.5],axis=1))
    faces=np.concatenate(faces)
    p,l=tr.latlon(*faces.T)
    subtree=cKDTree(xyz(p,l))
    _,idx=subtree.query(xyz(lat,lon))
    recomputed=gc_km(lat,lon,p[idx],l[idx])
    assert np.allclose(dsea,recomputed,atol=.00008,rtol=0)
    baseline=90+240*(-np.expm1(-recomputed/450))
    assert np.all(recomputed>90)
    reproduced=np.maximum(baseline+rough[ring],coarse[ring])
    rec_error=float(np.max(abs(reg-reproduced)))
    assert rec_error<.001
    maps=EV/'cg27/stages_r2/out'
    checked_sha(maps/'NETWORK.npz',NETWORK)
    checked_sha(maps/'STAGES.json',doc['stage_controls_sha256'])
    with np.load(maps/'NETWORK.npz') as f:
        wet=f['native_yx']
        waterlevel=stage*f['stage_fraction']
        receivers=f['receiver_yx']
        terminal=f['terminal_ocean_yx']
        distances=f['distance_to_sea_m']
    loc={tuple(v):w for v,w in zip(wet,waterlevel)}
    marine=set(map(tuple,terminal))
    falls=np.array([lev-loc.get(tuple(v),0.) for lev,v in zip(waterlevel,receivers)])
    assert np.all(falls>0) and all(tuple(v) in loc or tuple(v) in marine for v in receivers)
    stagecart={tuple(r['native_yx']):r['stage_m'] for r in doc['channels']}
    assert len(stagecart)==55 and all(abs(loc[k]-v)<1.e-11 for k,v in stagecart.items())
    # Check the full authored centre routes from lake to each sea by their existing normalized grades.
    charts=[]
    for refpath,expected in [('mr27/divlow_r1/out/d000','9b7f616f0e42f4c3c5678de8583ccd5710a232567d61514c365db46a289c50ea')]:
        journal=EV/refpath/'journal'
        commit=journal/'commit-000001.json'
        checked_sha(commit,expected)
        blob=load_json(commit)['blob']
        checked_sha(journal/blob['path'],blob['sha256'])
        with np.load(journal/blob['path']) as f:
            for name in ('outlet_1','outlet_2'):
                profile=f[name]
                assert profile[0,3]>0 and profile[-1,3]==0
                rat=profile[:,3]/profile[0,3]
                surface=rat*stage
                grade=-np.diff(surface)/np.diff(profile[:,2])*1000
                assert np.all(grade>0) and surface[0]==stage and surface[-1]==0
                charts.append(dict(outlet=name,stations=len(surface),course_km=float(profile[-1,2]/1000),
                    mean_fall_m_per_km=float(stage/(profile[-1,2]/1000)),
                    minimum_fall_m_per_km=float(np.min(grade)),maximum_fall_m_per_km=float(np.max(grade))))
    cliffs=[]
    banks={}
    for (y,x),wlev in sorted(stagecart.items()):
        for dy,dx in ((-1,0),(0,-1),(0,1),(1,0)):
            ground=z[y+dy-a,x+dx-b]
            if np.isfinite(ground):
                cliffs.append(float(ground)-wlev)
                key=(y+dy,x+dx)
                banks.setdefault(key,[]).append((wlev,(y,x)))
    bank_controls=[]
    for key,adjacent in sorted(banks.items()):
        ground=float(z[key[0]-a,key[1]-b])
        water,face=max(adjacent)
        if ground<water:
            bank_controls.append(dict(dry_native_yx=list(key),highest_water_neighbour_yx=list(face),
                ground_m=ground,water_surface_m=water,background_deficit_m=water-ground,
                native_dry_centre_target_m=water+.5,required_local_raise_m=water+.5-ground))
    (out/'BANK_CONTROLS.json').write_text(json.dumps(dict(
        status='native constraints for fine bank construction',regional_stage_sha256=STAGE,
        convention='Existing dry-cell area and immediate facing water edge are preserved. Tie the wetted edge to water, and bring the inland dry native bearing up to at least 0.50 m clear of the highest face. The freeboard is an engineering fit.',
        affected_dry_native_cells=bank_controls),indent=2,allow_nan=False)+'\n',encoding='utf-8')
    witness=[]
    for y in (2332,2333,2334,2335):
        neighbour=z[y-a,7105-b]
        witness.append(dict(native_bank_yx=[y,7105],native_channel_yx=[y,7104],
                            bank_native_class=int(cls[y-a,7105-b]),
                            ground_m=float(neighbour) if np.isfinite(neighbour) else None,water_m=float(loc[y,7104])))
    d13=load_json(HERE/'reference_r2/out/REGIONAL_GRADE.json')
    raw_grade=(240./450.)*np.exp(-recomputed/450.)
    slope_sensitivity={}
    for name,g in [('D11',1.0),('10pct_gentler',.9),('10pct_steeper',1.1)]:
        candidate=np.maximum(90+g*(baseline-90)+rough[ring],coarse[ring])
        slope_sensitivity[name]=float(np.average(candidate,weights=area)-35)
    np.savez_compressed(out/'CHANNEL_WATER.npz',native_yx=wet,water_m=waterlevel,receiver_yx=receivers,
                        terminal_ocean_yx=terminal,distance_to_sea_m=distances)
    result=dict(status='PASS',field_sha256=FIELD,stage_sha256=STAGE,channel_water=file_identity(out/'CHANNEL_WATER.npz'),
        regional_lake_stage_m=stage,area_weighted_mean_m=stage+35,shore_cells=int(immediate.sum()),
        minimum_dry_bank_minus_lake_m=float(np.min(z[immediate])-stage),ring_cells=len(area),
        source_datum_reconstruction_error_m=rec_error,
        independent_marine_distance_max_difference_km=float(np.max(abs(dsea-recomputed))),
        true_geodesic_regional_terrain_rise_m_per_km_range=[float(raw_grade.min()),float(raw_grade.max())],
        wisconsin_50km_dry_gradient_m_per_km=d13['primary']['grade_m_per_km'],
        regional_gradient_sensitivity_stage_m=slope_sensitivity,charted_outlets=charts,
        classified_channel_cells=len(wet),class3_minimum_receiver_drop_m=float(falls.min()),
        local_class3_rows=len(stagecart),dry_bank_faces_in_24_74=len(cliffs),
        bank_face_min_max_clearance_m=[float(min(cliffs)),float(max(cliffs))],
        bank_faces_below_water=sum(v<0 for v in cliffs),distinct_dry_banks_for_local_adjustment=len(bank_controls),
        bank_controls=file_identity(out/'BANK_CONTROLS.json'),eastern_reach=witness,
        limitation='Continental regional means and freshwater water levels on a rebuilt native model. Finer shore, bed, land relief and discharge remain separate production surfaces.')
    (out/'CHECK.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('root','work','out'):
        p.add_argument('--'+k,type=Path,required=True)
    opts=p.parse_args()
    opts.out.mkdir(exist_ok=True,parents=True)
    try:
        run(opts.out)
    except Exception:
        (opts.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
