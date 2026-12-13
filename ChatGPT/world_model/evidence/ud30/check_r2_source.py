"""Read the constructed P9 products and trace every original height to its mapped shore."""
import os
from pathlib import Path
import numpy as np
from scipy import ndimage
from cearoi_metric_v1 import RADIUS_KM
from cearoi_native_geom_v1 import NativeTransform
from world_model.lp_river_meanders import TRANSFORM
from world_model.lp_district_window import INPUTS,grid_window
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from census import HERE,EV,cli,save

MOVES=np.array([(-1,0),(0,-1),(0,1),(1,0),(-1,-1),(-1,1),(1,-1),(1,1),(0,0)],np.int32)
def run(work,out):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    folder=sorted(HERE.glob('build_r*/out/BUILD.json'))[-1].parent
    build=load_json(folder/'BUILD.json');source=build['inputs'];bbox=source['native_bbox']
    declared.require_inside('lp',bbox,root=root);a,b,c,d=bbox
    landform=HERE/'census_r1/out/CONTROLS.npz'
    assert file_identity(landform)==source['controls']
    raster=folder/'TERRAIN.npz';assert file_identity(raster)==build['terrain']
    frame=build['frame'];tr=NativeTransform.from_json(root/TRANSFORM)
    with np.load(raster) as f:
        h=f['terrain_m'];stage=f['water_surface_m'];code=f['receiver_code']
        latitude=f['latitude'];longitude=f['longitude'];head=f['head_fine_yx']
    with np.load(landform) as q:
        ctrl=q['valid'];approved=q['route'];basins=q['source'];env=q['envelope_m']
    native=grid_window(root/INPUTS['partition'][0],'cls',bbox)
    lakes=grid_window(root/INPUTS['partition'][0],'lake_id',bbox)
    active=np.isfinite(h);wet=np.isfinite(stage);dry=active&~wet;sea=wet&(stage==0);fresh=wet&~sea
    assert np.array_equal(active,code!=255) and np.array_equal(code==8,sea)
    assert (h[dry]>0).all() and (stage[wet]>h[wet]).all()
    r,s=np.where(active);nr=a+r//frame['sub_y'];nc=b+s//frame['sub_x']
    coord=np.s_[nr-a,nc-b];water=wet[r,s];marine=sea[r,s]
    assert np.all((native[coord]==12)|marine) and not np.any(lakes[coord])
    assert np.all((nr[marine]==approved[-1,0])&(nc[marine]==approved[-1,1]))
    assert np.all(native[coord][marine]==0) and np.all(ctrl[coord][~marine])
    assert basins[tuple(approved[0]-[a,b])] and fresh[tuple(head)]
    assert np.all((frame['sub_y']*(c-a),frame['sub_x']*(d-b))==np.array(h.shape))
    addr=np.ravel_multi_index((r,s),h.shape);dirs=MOVES[code[r,s]];rr=r+dirs[:,0];ss=s+dirs[:,1]
    assert np.all(active[rr,ss])
    runout=np.ravel_multi_index((rr,ss),h.shape)
    level=np.where(wet,stage,h);drop=level[r,s]-level[rr,ss]
    assert (drop[~marine]>0).all() and not np.any(water&~wet[rr,ss])
    assert np.all(~marine|(addr==runout))
    # Check all eight downhill grades independently in bounded row stripes.
    ns=RADIUS_KM*1000*np.radians(-np.diff(latitude).mean())
    ew=RADIUS_KM*1000*np.cos(np.radians(latitude))*np.radians(np.diff(longitude).mean())
    assert max(ns,ew.max())<=50.+1e-7 and min(ns,ew.min())>=45.
    observed=drop/np.maximum(.001,np.hypot(dirs[:,0]*ns,dirs[:,1]*ew[r]))
    largest=0.
    for v,u in MOVES[:-1]:
        iy=r+v;ix=s+u;ok=(iy>=0)&(ix>=0)&(iy<h.shape[0])&(ix<h.shape[1])&~marine
        jj=np.flatnonzero(ok);jj=jj[active[iy[jj],ix[jj]]]
        alt=(level[r[jj],s[jj]]-level[iy[jj],ix[jj]])/np.hypot(v*ns,u*ew[r[jj]])
        largest=max(largest,float(np.max(alt-observed[jj])))
    assert largest<1e-9,largest
    terminal=np.arange(h.size,dtype=np.int32);terminal[addr]=runout
    for i in range(h.size.bit_length()):terminal=terminal[terminal]
    assert sea.ravel()[terminal[addr]].all()
    recv_native=np.stack((a+rr//frame['sub_y'],b+ss//frame['sub_x']),axis=1)
    crosses=np.any(np.c_[nr//96,nc//96]!=recv_native//96,axis=1)
    seam640=(r//640!=rr//640)|(s//640!=ss//640)
    area=RADIUS_KM**2*np.radians(frame['dlon_deg'])*(np.sin(np.radians(latitude+frame['dlat_deg']/2))-np.sin(np.radians(latitude-frame['dlat_deg']/2)))
    sample_area=area[r];block=nr//96*1000+nc//96
    areas={};counts={}
    for key in np.unique(block[~water]):
        ix=(block==key)&~water;name=f'{key//1000}/{key%1000}'
        counts[name]=int(ix.sum());areas[name]=float(sample_area[ix].sum())
    assert np.count_nonzero(dry)==sum(counts.values())==build['dry_cells']
    assert np.count_nonzero(wet)==build['wet_cells'] and np.count_nonzero(sea)==build['marine_cells']
    # The signed native class is respected at every constructed bank, and each
    # original river bearing still falls on watered fine ground in its native footprint.
    water_n=np.zeros((c-a,d-b),bool);water_n[nr[water]-a,nc[water]-b]=True
    assert water_n[tuple((approved-[a,b]).T)].all()
    assert source['marked_river_cells']==0 and source['overlapping_earlier_rectangles']==[]
    dry_grades=np.degrees(np.arctan(observed[~water]));wet_grades=observed[water&~marine]*1000
    relief_span=[float(h[dry].min()),float(h[dry].max())]
    save(out/'VERIFIED.json',dict(status='PASS',build=str((folder/'BUILD.json').relative_to(HERE).as_posix()),source=file_identity(raster),
        all_63_native_route_bearings_wet=True,raw_drained_dry=build['dry_cells'],raw_drained_fresh=int(fresh.sum()),
        native_east_shore=approved[-1].tolist(),source_water_m=float(stage[tuple(head)]),actual_marine_terminal_count=int(np.unique(terminal[addr]).size),
        meridional_pitch_m=float(ns),zonal_pitch_range_m=[float(ew.min()),float(ew.max())],water_depth_m=[float((stage-h)[wet].min()),float((stage-h)[wet].max())],
        dry_hypsometry_m=np.percentile(h[dry],[0,25,50,75,100]).tolist(),raw_hillside_slopes_degrees=np.percentile(dry_grades,[50,90,99,100]).tolist(),
        flow_slopes_m_per_km=np.percentile(wet_grades,[0,50,100]).tolist(),dry_samples_by_block=counts,dry_area_by_block_km2=areas,
        dry_area_km2=sum(areas.values()),raw_edges_across_geographic_blocks=int(crosses.sum()),raw_edges_across_export_faces=int(seam640.sum()),
        greatest_available_grade_minus_selected=largest,water_samples=int(wet.sum()),terminal_stage_m=0.,
        origin_provenance=source['route_sha'],any_authored_mega_or_cargo_route_overlap=False))

if __name__=='__main__':cli(run)
