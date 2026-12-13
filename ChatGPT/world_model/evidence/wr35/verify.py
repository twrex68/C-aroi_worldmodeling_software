"""Independent raster, forest, stage, cargo, land ownership and native-resolution relief readback."""
import csv
import os
from pathlib import Path

import numpy as np
import rasterio
from PIL import Image
from rasterio.windows import Window

from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
BASE='restart/whole-LP/catalog-9db11b41cf5f/BUILD.json'
MOVES=[(0,0),(-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1)]


def verify_drainage(ground,stage,saved,ns,ew):
    h,w=ground.shape
    wet=np.isfinite(stage);dry=np.isfinite(ground)&~wet
    p=np.pad(np.where(wet,stage,ground),1,constant_values=np.nan)
    rows,cols=np.where(dry)
    pointer=np.arange(h*w,dtype=np.int32)
    steps=np.zeros((h,w),np.float32)
    for start in range(0,h,144):
        stop=min(h,start+144)
        crop=p[start+1:stop+1,1:w+1]
        known=dry[start:stop]
        best=np.zeros_like(crop);selected=np.zeros(crop.shape,np.uint8)
        for i,(dy,dx) in enumerate(MOVES[1:],1):
            candidate=p[start+dy+1:stop+dy+1,dx+1:dx+w+1]
            score=(crop-candidate)/np.hypot(dy*ns,dx*ew[start:stop,None])
            better=known&(score>best)
            if dy and dx:
                better &= np.isfinite(p[start+1:stop+1,dx+1:dx+w+1])&np.isfinite(p[start+dy+1:stop+dy+1,1:w+1])
            best[better]=score[better];selected[better]=i
        assert np.array_equal(saved[start:stop][known],selected[known]) and (selected[known]>0).all()
        steps[start:stop]=np.rad2deg(np.arctan(best))
    offsets=np.array(MOVES)[saved[rows,cols]]
    index=rows*w+cols
    pointer[index]=(rows+offsets[:,0])*w+cols+offsets[:,1]
    direct=int(np.sum(wet.ravel()[pointer[index]]))
    for _ in range(32):
        further=pointer[pointer[index]]
        if np.array_equal(further,pointer[index]):break
        pointer[index]=further
    else:raise ValueError('Unresolved dry drainage cycle')
    tips=pointer[index]
    assert wet.ravel()[tips].all()
    return dict(dry=int(len(rows)),all_dry_reach_checked_channel=True,direct_bank_outlets=direct,
                distinct_receiving_water_cells=int(len(np.unique(tips))),
                steepest_downhill_degrees_p50_p90_p99_max=np.percentile(steps[dry],[50,90,99,100]).tolist())


def main(args):
    data=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=data)
    store=Path(load_json(POLICY)['destination'])
    exports=max(HERE.glob('export_r*/out/PUBLISHED.json'),key=lambda p:int(p.parents[1].name.split('_r')[1]))
    installed=load_json(exports)
    build=max(HERE.glob('build_r*/out/BUILD.json'),key=lambda p:int(p.parents[1].name.split('_r')[1]))
    report=load_json(build);declared.require_inside('lp',report['native_bbox'],root=data)
    seal=load_json(store/installed['release'])
    assert all(file_identity(store/path)==ident for path,ident in seal['files'].items())
    with np.load(store/installed['restart']) as packet:
        dirs=packet['receiver'];ns=float(packet['ns']);ew=packet['ew'];aff=packet['affine']
        origin=packet['native_bbox'][:2];units=packet['subdivision']
        with rasterio.open(store/installed['terrain']) as ds:
            ground,stage=ds.read();tr=ds.transform
            assert np.array_equal(aff,tr.to_gdal()) and ds.crs.is_geographic
            np.testing.assert_array_equal(ground,packet['elevation'])
            np.testing.assert_array_equal(stage,packet['stage'])
            assert '10512070' in ds.crs.to_wkt() and np.isfinite(ground[np.isfinite(stage)]).all()
    wet=np.isfinite(stage);dry=np.isfinite(ground)&~wet
    drainage=verify_drainage(ground,stage,dirs,ns,ew)
    assert drainage['dry']==sum(row['dry'] for row in installed['blocks'].values())
    h,w=ground.shape
    # Independent area calculation on the exported georeferenced sphere, partitioned by owner block.
    by={}
    block_row=(origin[0]+np.arange(h)//units[0])//96
    block_col=(origin[1]+np.arange(w)//units[1])//96
    north=np.deg2rad(tr.f+np.arange(h)*tr.e);south=north+np.deg2rad(tr.e)
    row_area=10512.070**2*np.deg2rad(tr.a)*(np.sin(north)-np.sin(south))
    for row in np.unique(block_row):
        for col in np.unique(block_col):
            ix=np.ix_(block_row==row,block_col==col)
            dry_rows=dry[ix].sum(1);wet_rows=wet[ix].sum(1)
            if dry_rows.sum()+wet_rows.sum()==0:continue
            key=f'{row}/{col}';a=row_area[block_row==row]
            by[key]=dict(dry=int(dry_rows.sum()),wet=int(wet_rows.sum()),dry_km2=float(dry_rows@a),wet_km2=float(wet_rows@a))
            for name,value in by[key].items():
                np.testing.assert_allclose(value,report['blocks'][key][name],rtol=0,atol=1.e-7)
    assert set(by)==set(report['blocks'])
    geo=load_json(store/'restart/inland/south/grid.json')['affine_native_centers_to_lonlat']
    base=load_json(store/BASE)
    with (store/base['land_coverage_table']).open(encoding='utf-8',newline='') as f:
        old={row['block']:row for row in csv.DictReader(f)}
    for block in installed['blocks']:
        assert old[block]['block_district']=='LP-E021' and int(old[block]['distinct_50m_dry_samples'])==0
    from rasterio.warp import transform_bounds
    fjord=max((store/'releases').glob('northern-fjords-v5-*.json'),key=lambda v:v.stat().st_mtime_ns)
    entry=load_json(fjord)
    master=next(k for k in entry['files'] if k.endswith('.vrt'))
    assert file_identity(store/master)==entry['files'][master]
    with rasterio.open(store/master) as fj,rasterio.open(store/installed['terrain']) as land:
        projected=transform_bounds(land.crs,fj.crs,*land.bounds,densify_pts=151)
        fjbounds=fj.bounds
        # Use the whole published mosaic, including every historical fjord tile inside it.
        separated=max(fjbounds.left-projected[2],projected[0]-fjbounds.right,
                      fjbounds.bottom-projected[3],projected[1]-fjbounds.top)
        assert separated>100.,(projected,fjbounds)
    east=base['production_readbacks']['eastern_plain_coastal_joins']['dry_samples_by_block']
    assert set(east).isdisjoint(installed['blocks'])
    arm=load_json(HERE.parent/'nr34/maskcheck_r1/out/CHECK.json')['physical_blocks']
    assert set(arm).isdisjoint(installed['blocks'])
    from scipy import ndimage
    # Cardinal neighbours give an open-water route with a real shared edge at every step.
    deep_label,deep_count=ndimage.label(wet&(stage-ground>=6.0))
    wet_label,wet_count=ndimage.label(wet)
    axis_labels=set();lane_labels=set();axis_height=[];signed_axis=[]
    total=strong=passing=0; extrema=[];spans=[];grades=[];figs=[];wpl=[]
    for path in sorted((store/'water/inland/south').glob('*.npz')):
        first,last=map(int,path.stem.split('-'))
        if last*50<=755000 or first*50>=950000:continue
        saved=load_json(store/'releases'/('inland-water-south-'+str(first).zfill(5)+'.json'))
        rel=path.relative_to(store).as_posix()
        assert file_identity(path)==saved['files'][rel]
        with np.load(path) as f:
            # One raster cell of endpoint support is required for nearest-centre comparison.
            key=(f['chainage_m']>=755100)&(f['chainage_m']<=949900)
            yy=f['native_y'][key];xx=f['native_x'][key]
            lon=geo[0]+xx*geo[1];lat=geo[3]+yy*geo[5]
            cc=np.floor((lon-tr.c)/tr.a).astype(int);rr=np.floor((lat-tr.f)/tr.e).astype(int)
            assert (cc>=0).all() and (rr>=0).all() and (cc<w).all() and (rr<h).all()
            vals=stage[rr,cc];beds=ground[rr,cc];known=np.isfinite(vals)
            off=f['offset_m'];centre=np.argmin(abs(off))
            lane=abs(off)<=50.
            assert known[:,lane].all() and np.all(vals[:,lane]-beds[:,lane]>6.0025)
            total+=int(key.sum());passing+=int(known[:,lane].sum())
            width=f['water_width_m'][key]
            inner=abs(off[None,:]) < width[:,None]/2-100
            strong+=int(inner.sum())
            assert known[inner].all()
            wpl.extend(np.min(vals[:,lane]-beds[:,lane],axis=1))
            signed=f['stage_m'][key,centre];known_stages=vals[:,centre]
            signed_axis.extend(signed);axis_height.extend(known_stages)
            axis_labels.update(np.unique(wet_label[rr[:,centre],cc[:,centre]]).tolist())
            lane_labels.update(np.unique(deep_label[rr[:,lane],cc[:,lane]]).tolist())
            grades.extend(abs(known_stages-signed))
            spans.extend(known.sum(axis=1)*50.)
            extrema.extend(width)
            for m in (785000.,850000.,915000.):
                matched=np.flatnonzero(np.isclose(f['chainage_m'][key],m,rtol=0,atol=.001))
                if len(matched):
                    i=matched[0];figs.append((int(m/1000),int(rr[i,centre]),int(cc[i,centre])))
    assert total==3897 and max(grades)<.15
    assert len(axis_labels)==1 and len(lane_labels)==1 and 0 not in axis_labels|lane_labels
    assert max(np.diff(signed_axis))<.000001
    axis_rise=float(max(0.,np.max(np.diff(axis_height))))
    with rasterio.open(store/installed['shaded_relief']) as src:
        assert src.count==4 and src.transform==tr
        for y in range(0,h,320):
            n=min(320,h-y)
            visible=src.read(4,window=Window(0,y,w,n))!=0
            np.testing.assert_array_equal(visible,np.isfinite(ground[y:y+n]))
        views=[]
        for station,row,col in figs:
            # Exact native 50 m crop keeps the same point when comparing physical revisions.
            top=max(0,min(row-192,h-384));left=max(0,min(col-256,w-512))
            win=Window(left,top,512,384); rgba=np.moveaxis(src.read(window=win),0,-1)
            vis=rgba[:,:,3]>0
            rgb=np.where(vis[:,:,None],rgba[:,:,:3],np.uint8([236,235,229]))
            path=args.out/f'canyon-{station}km.png';Image.fromarray(rgb).save(path)
            views.append(dict(station_km=station,native_50m_coverage=float(vis.mean()),height=384,width=512,view=path.name))
    assert len(views)==3
    releases=sorted(HERE.glob('export_r*/out/PUBLISHED.json'),key=lambda p:int(p.parents[1].name.split('_r')[1]))
    prior=load_json(releases[-2] if len(releases)>1 else releases[-1])
    revision=None
    if prior['release']!=installed['release']:
        with rasterio.open(store/prior['terrain']) as previous:
            before,oldstage=previous.read()
            np.testing.assert_array_equal(oldstage,stage)
            np.testing.assert_array_equal(before[wet],ground[wet])
            both=np.isfinite(before)&dry
            diff=ground[both]-before[both]
            revision=dict(old_release=prior['release'],same_wet_bed_stage=int(wet.sum()),common_dry=int(both.sum()),
                          absolute_ground_change_p50_p90_p99_max_m=np.percentile(abs(diff),[50,90,99,100]).tolist(),
                          mean_ground_change_m=float(diff.mean()),dry_changed_over_one_m=int((abs(diff)>1).sum()),
                          removed_from_candidate_dry=int((np.isfinite(before)&~dry&~wet).sum()),
                          newly_joined_receiving_dry=int((dry&~np.isfinite(before)).sum()))
    result=dict(status='PASS',registry=declared.record()['registry_sha256'],release=installed['release'],revision=revision,
         terrain=installed['terrain'],shaded_relief=installed['shaded_relief'],blocks=installed['blocks'],land_drainage=drainage,
         continuous_4_connected_water_and_deep_cargo_lane=True,wet_components=int(wet_count),
         separate_components_at_6m=int(deep_count),maximum_local_sampling_rise_along_raster_axis_m=axis_rise,
         signed_axis_downstream_fall_m=float(signed_axis[0]-signed_axis[-1]),
         original_inland_sections=total,wet_rows_in_two_ship_lane=total,inner_water_samples=strong,passing_lane_samples=passing,
         checked_passing_lane_width_m=100.,minimum_raster_lane_depth_m=float(min(wpl)),largest_water_level_difference_m=float(max(grades)),
         signed_width_min_max_m=[float(min(extrema)),float(max(extrema))],raster_wet_span_min_max_m=[float(min(spans)),float(max(spans))],
         wet_cells=int(wet.sum()),views=views,lower_bound_comparison=BASE,
         fjord_master=fjord.name,minimum_separation_from_entire_fjord_raster_m=float(separated),
         signed_water_strip_existing=True,disjoint_other_east_or_hill_fine_blocks=True,
         pending='Outward-draining backslopes, tributary contacts and both district-end joins need adjacent physical terrain. Seasonal cargo velocities remain unverified.')
    write(args.out/'CHECK.json',result)


if __name__=='__main__':dispatch(main)
