"""Resolve the drawn north arm, both water stages, the actual receiver shore and competing geography."""
import os
from pathlib import Path
import numpy as np
from scipy import ndimage
from cearoi_native_geom_v1 import NativeTransform
from world_model import lake_divergence as lv
from world_model.evidence.wa33.common import POLICY,NET,BASE,prior,dispatch,write
from world_model.lp_mega_rivers import REFERENCE
from world_model.lp_district_window import grid_window,INPUTS,rift_window
from world_model.lp_terrain_bindings import LPGeologyMap
from world_model.lp_river_meanders import TRANSFORM,TRANSFORM_SHA
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity

HERE=Path(__file__).resolve().parent
EV=HERE.parent
OLD='restart/northeastern-drawn-river/lake-to-estuary-v1/terrain-controls.npz'
SIGNED='drainage/northeastern-lake/fine-grades-v1/both-marked-outlet-grades-50m.npz'


def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    store=Path(load_json(POLICY)['destination'])
    graph_path=HERE.parents[3]/REFERENCE['path'];assert file_identity(graph_path)['sha256']==REFERENCE['sha256']
    graph=load_json(graph_path);case=graph['divergent_lakes'][0]
    courses=lv.branches(graph,case['water_body']);box=lv.native_box(courses,graph['native_shape'])
    declared.require_inside('lp',box,root=root)
    land,_,cls=lv.land_footprint('lp',root,graph,box)
    rs,cs=lv.shore_routes(courses,land,box);route=rs[0]+box[:2]
    proof=load_json(store/'drainage/northeastern-lake/fine-grades-v1/GRADES.json')
    record=proof['outlet_grades'][0];assert record['contacts']==cs[0]
    assert case['outlets'][0]['edge_ids']==['ink-01-e01']
    signed=prior(store,'northeastern-lake-complete-water-grade-controls-v1',SIGNED)
    with np.load(signed) as f: fine=f['stations'][:f['offsets'][1]]
    assert fine[0,-1]==proof['lake_stage_m'] and fine[-1,-1]==0 and np.all(np.diff(fine[:,-1])<0)
    tr=NativeTransform.from_json(root/TRANSFORM)
    assert file_identity(root/TRANSFORM)['sha256']==TRANSFORM_SHA
    lat0,lon0=map(float,tr.latlon(0,0));lat1,lon1=map(float,tr.latlon(1,1))
    y=(fine[:,1]-lat0)/(lat1-lat0);x=(fine[:,2]-lon0)/(lon1-lon0)
    assert np.allclose([y[0],x[0]],record['first_yx']) and np.allclose([y[-1],x[-1]],record['last_yx'])
    radius=13
    lo=route.min(axis=0)-radius;hi=route.max(axis=0)+radius+1;rect=[*lo.tolist(),*hi.tolist()]
    declared.require_inside('lp',rect,root=root)
    part=root/INPUTS['partition'][0]
    cls=grid_window(part,'cls',rect);lake=grid_window(part,'lake_id',rect)
    salt,_=ndimage.label((cls<=1)&(lake==0))
    oc=salt[tuple(route[-1]-lo)];assert oc>0
    sea=salt==oc
    water,_=ndimage.label(~((cls>=4)&(lake==0))&~sea)
    fresh=water==water[tuple(route[0]-lo)];assert water[tuple(route[0]-lo)]>0
    # Native gridclass 3 on a different drainage must not be reassigned to this arm.
    wet=fresh|sea
    east=prior(store,'northeastern-lake-to-existing-estuary-50m-v1',OLD)
    with np.load(east) as f:
        oldcoords=f['coords'];old=np.zeros(cls.shape,bool)
        p=oldcoords-lo;p=p[(p>=0).all(axis=1)&(p<cls.shape).all(axis=1)]
        old[tuple(p.T)]=True
    previous=np.zeros_like(old)
    for cohort in ('cj30/survey_r2','nj30/survey_r1','la33/survey_r1','ln33/survey_r1'):
        for row in load_json(EV/cohort/'out/CONTACTS.json')['contacts']:
            a,b,c,d=row.get('owner_box',row.get('owner'))
            if a<hi[0] and b<hi[1] and c>lo[0] and d>lo[1]:
                previous[max(lo[0],a)-lo[0]:min(hi[0],c)-lo[0],max(lo[1],b)-lo[1]:min(hi[1],d)-lo[1]]=True
    for row in load_json(EV/'co28/plan_r1/out/TILES.json')['existing']:
        a,b,c,d=row['box']
        if a<hi[0] and b<hi[1] and c>lo[0] and d>lo[1]:
            previous[max(lo[0],a)-lo[0]:min(hi[0],c)-lo[0],max(lo[1],b)-lo[1]:min(hi[1],d)-lo[1]]=True
    for p in load_json(EV/'fb28/export_r1/out/PUBLISHED.json')['spatial_units']:
        a,b,c,d=p['native_bbox']
        if a<hi[0] and b<hi[1] and c>lo[0] and d>lo[1]:
            previous[max(lo[0],a)-lo[0]:min(hi[0],c)-lo[0],max(lo[1],b)-lo[1]:min(hi[1],d)-lo[1]]=True
    geo=LPGeologyMap.load();yy,xx=np.ogrid[lo[0]:hi[0],lo[1]:hi[1]];bits=geo.sample(yy,xx)
    rift=rift_window(root/INPUTS['rift_floor'][0],rect)
    with np.load(prior(store,'24-74-absolute-water-001',BASE)) as f:
        base_bbox=f['native_bbox_yx'];base=f['regional_ground_m'].copy()
    base_crop=np.full(cls.shape,np.nan)
    a,b=base_bbox[:2];c,d=base_bbox[2:]
    y0,x0=np.maximum(lo,[a,b]);y1,x1=np.minimum(hi,[c,d])
    base_crop[y0-lo[0]:y1-lo[0],x0-lo[1]:x1-lo[1]]=base[y0-a:y1-a,x0-b:x1-b]
    signed_geo=np.unique(np.floor(np.column_stack((y,x))+.5).astype(int),axis=0)
    s=tuple((signed_geo-lo).T);natural=np.column_stack((y,x))
    packet=args.out/'CONTROL.npz'
    np.savez_compressed(packet,route_yx=route,station_yx=natural,station_m=fine[:,0],stage_m=fine[:,-1],bbox=rect,cls=cls,lake_id=lake,
          visible_lake_support=fresh,visible_sea_support=sea,old_water=old,prior_land=previous,rift=rift,geology=bits,
          regional_ground_m=base_crop,transform=[lat0,lon0,lat1-lat0,lon1-lon0])
    def field(v):
        keys,count=np.unique(v[s],return_counts=True)
        return dict(zip(map(str,keys.tolist()),count.tolist()))
    write(args.out/'GEOGRAPHY.json',dict(status='PASS',source_graph=REFERENCE,source_grade=file_identity(signed),signed_edge=case['outlets'][0],
          control=file_identity(packet),source_eastern_water=file_identity(east),route_native=len(route),native_for_signed_stations=len(signed_geo),
          stage_m=[float(fine[0,-1]),float(fine[-1,-1])],shore=record,native_grade_layers=dict(cls=field(cls),lake_id=field(lake),
          geology=field(bits),old_water=field(old),prior_land=field(previous),rift=field(rift),finite_regional_ground=field(np.isfinite(base_crop))),
          sample_step_yx_km=tr.step_km(float(np.mean(fine[:,1]))),coastal_margin_native=radius,
          registry=declared.record()['registry_sha256']))


if __name__=='__main__':dispatch(main)
