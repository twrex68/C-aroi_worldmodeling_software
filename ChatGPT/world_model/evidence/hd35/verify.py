"""Independently inspect installed tiles, raw D8 receivers, rift facings, footprint and terrain relief."""
import csv
import os
from pathlib import Path

import numpy as np
import rasterio
from rasterio.windows import Window
from scipy import ndimage
from world_model.evidence.wa33.common import POLICY,dispatch,write
from scipy.spatial import cKDTree
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
R=10512.070


def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    store=Path(load_json(POLICY)['destination']);pub=load_json(HERE/'export_r1/out/PUBLISHED.json')
    receipt=pub['release'];m=load_json(store/receipt['manifest'])
    assert file_identity(store/receipt['manifest'])['sha256']==receipt['sha256']
    for name,ref in m['files'].items():assert file_identity(store/name)==ref
    def item(suffix):return next(store/p for p in m['files'] if p.endswith(suffix))
    info=load_json(item('tile-geometry.json'))
    with np.load(item('terrain-and-drainage.npz')) as f:
        p=f['coords'];z=f['height'];codes=f['codes'];marine=f['marine'];signed=f['ruled'];h,w=map(int,f['subdivision'])
        lat,lon,dy,dx=map(float,(f['lat'],f['lon'],f['dy'],f['dx']))
    with np.load(item('/receivers.npz')) as f:
        np.testing.assert_array_equal(f['coords'],p);np.testing.assert_array_equal(f['codes'],codes)
        moves=f['moves']
    with np.load(item('/geography.npz')) as f:
        box=f['bbox'];dry=f['dry'];wet=f['marine'];patch=f['signed'];background=f['background'];share=f['ordinary_share']
    declared.require_inside('lp',box.tolist(),root=root)
    local=p-box[:2];np.testing.assert_array_equal(np.argwhere(dry|wet)+box[:2],p)
    np.testing.assert_array_equal(wet[tuple(local.T)],marine);np.testing.assert_array_equal(patch[tuple(local.T)],signed)
    # Re-read detailed signed floor geometry independently of the saved survey.
    floorfile=root/'v3_new_world/modeling/intermediates/rf1/heights_v16_20260923_v12/authored_floor_outline_native.npy'
    assert file_identity(floorfile)['sha256']=='32a8e71ac7c08de06ef7299be204384fac8624d8e8a924bb4c4ee2dd51231cee'
    raw=np.unpackbits(np.load(floorfile))[:1389*1389].reshape(1389,1389)
    rows,cols=np.indices(dry.shape);yy=rows+box[0]-2254;xx=cols+box[1]-4537
    valid=(yy>=0)&(yy<1389)&(xx>=0)&(xx<1389)
    floor=np.zeros(dry.shape,bool);floor[valid]=raw[yy[valid],xx[valid]];assert not (floor&dry).any()
    rift_faces=sum(np.sum(patch&np.roll(floor,(a,b),(0,1))) for a,b in ((0,1),(0,-1),(1,0),(-1,0)))
    assert rift_faces==160 and patch.sum()==3081
    low=p.min(axis=0);high=p.max(axis=0)+1;div=np.array([h,w])
    heights=np.empty_like(z);wet_count=0
    with rasterio.open(store/pub['vrt']) as mosaic:
        assert mosaic.height==(high[0]-low[0])*h and mosaic.width==(high[1]-low[1])*w
        assert abs(mosaic.transform.a-dx)<1.e-12 and abs(mosaic.transform.e+dy)<1.e-12
        for tile in info['tiles_info']:
            x0,y0=tile['offset'][::-1];height,width=tile['shape']
            raw=mosaic.read(window=Window(x0,y0,width,height));expected=np.zeros(raw.shape[1:],bool)
            top,bot=np.array(tile['native_top']),np.array(tile['native_bottom'])
            ids=np.flatnonzero(((p>=top)&(p<bot)).all(axis=1))
            for k in ids:
                y,x=(p[k]-top)*div
                rows=np.s_[y:y+h,x:x+w]
                actual=raw[int(marine[k])][rows];np.testing.assert_array_equal(actual,z[k])
                assert np.isnan(raw[int(not marine[k])][rows]).all()
                heights[k]=actual;expected[rows]=True;wet_count+=int(marine[k])*h*w
            assert np.array_equal(np.isfinite(raw[0])|np.isfinite(raw[1]),expected)
    assert wet_count==pub['marine_fine_samples']
    ns=R*1000*np.radians(dy);ew=R*1000*np.radians(dx)*np.cos(np.radians(lat-p[:,0]*h*dy))
    yy,xx=np.indices((h,w));idx={tuple(c):k for k,c in enumerate(p)}
    receiver=np.arange(z.size,dtype=np.int32).reshape(z.shape);monotone=0
    max_roll=0.
    for k,(ry,rx) in enumerate(p):
        if marine[k]:continue
        adj=np.array([[idx.get((ry+a,rx+b),-1) for b in (-1,0,1)] for a in (-1,0,1)])
        best=np.zeros((h,w));winner=np.zeros((h,w),np.uint8)
        for ci,(a,b) in enumerate(moves[1:],1):
            y=yy+a;x=xx+b;j=adj[y//h+1,x//w+1];valid=j>=0
            if a and b:valid &= (adj[y//h+1,1]>=0)&(adj[1,x//w+1]>=0)
            drop=heights[k]-heights[j,y%h,x%w]
            slope=drop/np.hypot(a*ns,b*(ew[k]+ew[j])*.5)
            better=valid&(slope>best)
            winner[better]=ci;best[better]=slope[better]
        np.testing.assert_array_equal(winner,codes[k])
        assert winner.min()>0
        a,b=moves[winner].transpose(2,0,1);y=yy+a;x=xx+b
        j=adj[y//h+1,x//w+1];receiver[k]=(j*h+y%h)*w+x%w
        assert np.all(heights[k]>heights[j,y%h,x%w]);monotone+=h*w
    dest=receiver.ravel()
    for _ in range(31):
        next_dest=dest[dest]
        if np.array_equal(next_dest,dest):break
        dest=next_dest
    end=(dest//(h*w)).reshape(z.shape)
    assert np.all(marine[end]) and np.all(z[marine]==0.)
    counts={};areas={}
    for by,bx in np.unique(p[~marine]//96,axis=0):
        q=(~marine)&((p//96)==[by,bx]).all(axis=1)
        top=lat-(p[q,0]-.5)*h*dy;bottom=top-h*dy
        cell=R*R*np.radians(dx*w)*(np.sin(np.radians(top))-np.sin(np.radians(bottom)))
        key=f'{by}/{bx}';counts[key]=int(q.sum()*h*w);areas[key]=float(cell.sum())
        assert counts[key]==pub['physical_blocks'][key]['samples']
        assert abs(areas[key]-pub['physical_blocks'][key]['area_km2'])<.00001
    previous=load_json(store/'restart/whole-LP/catalog-9db11b41cf5f/BUILD.json')
    with (store/previous['land_coverage_table']).open(encoding='utf8',newline='') as f:
        seen={row['block']:int(row['distinct_50m_dry_samples']) for row in csv.DictReader(f) if row['block'] in counts}
    assert seen.keys()==counts.keys() and not any(seen.values())
    # One-kilometre windows use only genuine saved interior samples.
    relief=[];slopes=[]
    for k in np.flatnonzero(signed):
        zz=heights[k]
        gy,gx=np.gradient(zz,ns,ew[k]);slopes.extend(np.rad2deg(np.arctan(np.hypot(gx[::5,::5],gy[::5,::5]))).ravel())
        span_y=int(round(1000/ns));span_x=int(round(1000/ew[k]))
        for y in range(0,h-span_y+1,span_y):
            for x in range(0,w-span_x+1,span_x):
                relief.append(np.ptp(zz[y:y+span_y,x:x+span_x]))
    fitted_sources=load_json(HERE.parent/'le34/survey_r1/out/COURSES.json')
    observed_segments=0
    min_native_clearance=np.inf
    occupied=cKDTree(p.astype(float))
    for name,key,sourcekey in [('drainage/drawn-rivers/9c360b7a47a1/plain-river-courses-50m.npz','native_yx','main_source'),
            ('drainage/northeastern-lake/fine-grades-v1/both-marked-outlet-grades-50m.npz','stations','divergent_outlets_source')]:
        assert file_identity(store/name)==fitted_sources[sourcekey]
        with np.load(store/name) as f:
            values=f[key];offset=f['offsets']
        if key=='stations':
            values=np.column_stack(((lat-values[:,1])/(h*dy),(values[:,2]-lon)/(w*dx)))
        for begin,finish in zip(offset,offset[1:]):
            points=values[begin:finish];ds=np.linalg.norm(np.diff(points,axis=0),axis=1)
            # Distance from centre to any point in its containing native square is <= sqrt(.5).
            # Subtract a complete maximum line segment for a conservative continuous lower bound.
            gap=float(occupied.query(points)[0].min()-np.sqrt(.5)-ds.max())
            assert gap>0,name
            min_native_clearance=min(min_native_clearance,gap);observed_segments+=len(ds)
    cargo_files=0;cargo_max=-np.inf
    for cargo_file in sorted((store/'water/inland').rglob('*.npz')):
        with np.load(cargo_file) as f:
            if 'native_x' in f and 'native_y' in f:
                x=f['native_x']
                if np.isfinite(x).any():
                    cargo_max=max(cargo_max,float(np.nanmax(x)));cargo_files+=1
    assert cargo_files>0 and cargo_max+.5<p[:,1].min()
    stage=heights[signed].mean(axis=(1,2));sloc=tuple(local[signed].T)
    lift=stage-background[sloc]
    receiver_native,count=np.unique(end[~marine],return_counts=True)
    write(args.out/'CHECK.json',dict(status='PASS',registry=declared.record()['registry_sha256'],manifest=receipt['manifest'],vrt=pub['vrt'],
        verified_tiles=len(info['tiles_info']),distinct_new_dry_samples=monotone,distinct_new_dry_km2=sum(areas.values()),
        contributing_dry_by_block=counts,contributing_area_km2_by_block=areas,prior_dry_in_physical_blocks=seen,
        native_rift_faces=160,overwritten_rift_floor=0,signed_samples=int(signed.sum()*h*w),
        existing_fitted_river_segments=observed_segments,minimum_fitted_river_clearance_native=min_native_clearance,
        cargo_water_files_examined=cargo_files,minimum_eastward_cargo_separation_native=float(p[:,1].min()-.5-cargo_max),
        signed_km2=areas['35/55'] if (p[signed]//96==[35,55]).all() and (~marine&(p//96==[35,55]).all(axis=1)).sum()==signed.sum() else pub['signed_area_km2'],
        marine_stages_zero=wet_count,all_dry_strict_absolute_descent=monotone,all_dry_terminal_marine=True,
        terminal_dry_counts={str(p[k].tolist()):int(v) for k,v in zip(receiver_native,count)},
        median_inner_outer_uplift_m=[float(np.median(lift[share[sloc]<.05])),float(np.median(lift[share[sloc]>.95]))],
        one_km_windows=len(relief),one_km_relief_p10_p50_p90_m=np.percentile(relief,[10,50,90]).tolist(),
        slope_p10_p50_p90_degrees=np.percentile(slopes,[10,50,90]).tolist(),
        predecessor_catalog_coverage=previous['land_coverage_table']))
if __name__=='__main__':dispatch(main)
