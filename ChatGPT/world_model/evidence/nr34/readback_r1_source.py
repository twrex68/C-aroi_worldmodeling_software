"""Verify every installed sample, routed receiver, two water contacts and actual measured sections."""
import csv
import os
from pathlib import Path
import numpy as np
import rasterio
from rasterio.windows import Window
from scipy import ndimage
from scipy.spatial import cKDTree
from world_model.evidence.wa33.common import POLICY,dispatch,write,prior
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity

HERE=Path(__file__).resolve().parent
EV=HERE.parent
DEST='northeastern-drawn-river/north-arm-v1'


def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    store=Path(load_json(POLICY)['destination']);pub=load_json(sorted(HERE.glob('export_r*/out/PUBLISHED.json'))[-1])
    ix=store/pub['release']['manifest'];assert file_identity(ix)['sha256']==pub['release']['sha256']
    catalog=load_json(ix)
    for name,identity in catalog['files'].items():assert file_identity(store/name)==identity
    with np.load(store/f'restart/{DEST}/terrain.npz') as f:
        p=f['coords'];z=f['ground_or_bed_m'];w=f['stage_m'];sea=f['sea_native'];lake=f['lake_native'];div=f['subdivisions']
        tie=f['bank_regional_tie'];trans=f['transform']
    with np.load(store/f'drainage/{DEST}/receivers.npz') as f:
        np.testing.assert_equal(p,f['coords']);wc=f['channel_to_sea'];bc=f['bank_to_water'];moves=f['moves']
    grid=load_json(store/f'restart/{DEST}/geometry.json')
    sy,sx=div;lo=p.min(axis=0);hi=p.max(axis=0)+1;lookup=np.full(hi-lo+2,-1,np.int32)
    ids=p-lo+1;lookup[tuple(ids.T)]=np.arange(len(p))
    wet=np.isfinite(w);dry=np.isfinite(z)&~wet;channel=wet&~sea[:,None,None]&~lake[:,None,None]
    assert (w[wet]>z[wet]).all()
    with rasterio.open(store/pub['vrt']) as virtual:
        assert '10512070' in virtual.crs.to_wkt() and np.isnan(virtual.nodata)
        assert virtual.descriptions==('Terrain or bed elevation','Water surface')
        for doc in grid['tiles_info']:
            y,x=doc['offset'];h,ww=doc['shape'];window=Window(x,y,ww,h)
            with rasterio.open(store/pub['vrt'].replace('river-and-banks.vrt',doc['name'])) as raster:
                a=raster.read();np.testing.assert_equal(a,virtual.read(window=window))
                assert raster.transform==virtual.window_transform(window)
            valid=np.zeros(a.shape,bool);start=lo+np.array([y,x])//div;stop=start+np.array([h,ww])//div
            for k in np.where(((p>=start)&(p<stop)).all(axis=1))[0]:
                yy,xx=(p[k]-start)*div
                np.testing.assert_equal(a[0,yy:yy+sy,xx:xx+sx],z[k])
                np.testing.assert_equal(a[1,yy:yy+sy,xx:xx+sx],w[k])
                valid[0,yy:yy+sy,xx:xx+sx]=np.isfinite(z[k]);valid[1,yy:yy+sy,xx:xx+sx]=wet[k]
            np.testing.assert_equal(np.isfinite(a),valid)
    ylocal,xlocal=np.indices((sy,sx));face_count=0;donors=0;outfaces=0
    combined=np.where(wet,w,z)
    def trace(code,values,active,locks):
        steps=np.arange(values.size,dtype=np.int32).reshape(values.shape)
        direct=0
        for k,pos in enumerate(ids):
            accepted=active[k];np.testing.assert_equal(code[k]>0,accepted)
            iy,ix=np.where(accepted)
            if not len(iy):continue
            yy,xx=moves[code[k,accepted]].T
            def points(a,b):
                y=iy+a;x=ix+b
                jj=lookup[pos[0]+y//sy,pos[1]+x//sx]
                return jj,y%sy,x%sx
            dest=points(yy,xx);assert (dest[0]>=0).all() and (values[k,accepted]>values[dest]).all()
            diagonal=(yy!=0)&(xx!=0)
            for step in ((yy,0),(0,xx)):
                side=points(*step);assert (side[0][diagonal]>=0).all() and np.isfinite(values[side][diagonal]).all()
            steps[k,accepted]=(dest[0]*sy+dest[1])*sx+dest[2]
            direct+=int(locks[dest].sum())
        ptr=steps.ravel()
        for _ in range(30):
            nxt=ptr[ptr]
            if np.array_equal(nxt,ptr):break
            ptr=nxt
        assert locks.ravel()[ptr[active.ravel()]].all()
        return direct
    outfaces=trace(wc,np.where(lake[:,None,None],np.nan,w),channel,wet&sea[:,None,None])
    face_count=trace(bc,combined,dry,wet)
    assert outfaces>0 and face_count>0
    for k in np.flatnonzero(lake):
        for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
            j=lookup[ids[k,0]+dy,ids[k,1]+dx]
            if j<0 or sea[j] or lake[j]:continue
            a=wet[k,-1,:] if dy==1 else wet[k,0,:] if dy==-1 else wet[k,:,-1] if dx==1 else wet[k,:,0]
            b=channel[j,0,:] if dy==1 else channel[j,-1,:] if dy==-1 else channel[j,:,0] if dx==1 else channel[j,:,-1]
            donors+=int((a&b).sum())
    assert donors>0
    with np.load(store/f'drainage/{DEST}/fitted-grade.npz') as f:
        line=f['yx'];s=f['measure'];stage=f['water'];floor=f['thalweg'];scale=f['scale'];shore=f['shore_idx']
    a,b=shore
    def get(points):
        g=np.floor((points-lo+.5)*div).astype(int)
        node=g//div
        safe=(node>=0).all(axis=1)&(node<hi-lo).all(axis=1)
        out=np.full(len(node),-1,np.int32);out[safe]=lookup[node[safe,0]+1,node[safe,1]+1]
        hit=out>=0;level=np.full(len(g),np.nan);ground=np.full(len(g),np.nan);idx=(out[hit],g[hit,0]%sy,g[hit,1]%sx)
        level[hit]=w[idx];ground[hit]=z[idx]
        return g,level,ground
    ten=np.r_[np.arange(s[0],s[-1],10.),s[-1]]
    xy=np.stack([np.interp(ten,s,v) for v in line.T],axis=1)
    native,observed,bed=get(xy);assert np.isfinite(observed).all() and np.isfinite(bed).all()
    step=np.diff(native,axis=0);assert np.abs(step).max()<=1
    corner=np.where((step!=0).all(axis=1))[0]
    for adjust in ((1,0),(0,1)):
        alt=native[corner]+step[corner]*adjust
        _,val,_=get((alt+.5)/div+lo-.5);assert np.isfinite(val).all()
    computed=np.interp(ten,s,stage);predicted_bed=np.interp(ten,s,floor)
    d=np.abs(observed-computed);error=np.abs(bed-predicted_bed)
    assert observed[0]==stage[0] and observed[-1]==0. and d.max()<.055 and error.max()<.15,(d.max(),error.max())
    stations=np.arange(3000.,s[b]-3000.,1000.)
    centers=np.stack([np.interp(stations,s,v) for v in line.T],axis=1)
    dxy=np.gradient(line*scale,axis=0);unit=dxy/np.linalg.norm(dxy,axis=1)[:,None]
    normal=np.stack([np.interp(stations,s,-unit[:,1]),np.interp(stations,s,unit[:,0])],axis=1)
    offsets=np.arange(-2400.,2401.,20.);pts=centers[:,None,:]+normal[:,None,:]*offsets[None,:,None]/scale
    _,wa,zz=get(pts.reshape(-1,2));wa=wa.reshape(len(stations),-1);zz=zz.reshape(wa.shape)
    ci=np.where(offsets==0)[0][0];ww=np.isfinite(wa);sizes=[]
    for row in ww:
        assert row[ci]
        left=np.flatnonzero(~row[:ci]);right=np.flatnonzero(~row[ci+1:])
        if len(left) and len(right):sizes.append(offsets[ci+right[0]]-offsets[left[-1]+1]+20.)
    assert len(sizes)>=.97*len(stations)
    with np.load(HERE/'survey_r1/out/CONTROL.npz') as f:
        old=f['old_water']|f['prior_land'];bbox=f['bbox'];regional=f['regional_ground_m'];cl=f['cls']
        assert not old[tuple((p-bbox[:2]).T)].any()
    known=np.isfinite(regional);inds=ndimage.distance_transform_edt(~known,return_distances=False,return_indices=True)
    reg=regional[tuple(inds)];ties=0
    for k in np.where(tie.any(axis=(1,2)))[0]:
        yy,xx=np.where(tie[k]);here=(p[k]-bbox[:2])[:,None]+np.array([(yy-sy//2)/sy,(xx-sx//2)/sx])
        np.testing.assert_allclose(z[k,yy,xx],ndimage.map_coordinates(reg,here,order=1,mode='nearest'),atol=1.e-11,rtol=0);ties+=len(yy)
    # The existing cargo terrain has its own native geometry, surveys, passing
    # controls and revision. Read all retained cargo water coordinate arrays.
    covered=[];xmin=np.inf;xmax=-np.inf;ymn=np.inf;ymx=-np.inf;otherkeys={}
    for file in sorted((store/'water/inland').rglob('*.npz')):
        with np.load(file) as f:
            if {'native_x','native_y'}<=set(f.files):
                x=f['native_x'];y=f['native_y']
                if np.isfinite(x).any():
                    xmin=min(xmin,np.nanmin(x));xmax=max(xmax,np.nanmax(x));ymn=min(ymn,np.nanmin(y));ymx=max(ymx,np.nanmax(y))
                    covered.append(str(file.relative_to(store)))
            else:
                otherkeys[str(file.relative_to(store))]=list(f.files)
    assert covered and xmax<lo[1]
    cargo=load_json(store/'restart/inland/cargo-round-trip-verified-v1.json')
    # Check the native physical rollup against the existing land catalog.
    baseline=load_json(store/'releases/build-catalog-a95790a54787.json')
    coverage=next(key for key in baseline['files'] if key.endswith('land-coverage.csv'))
    assert file_identity(store/coverage)==baseline['files'][coverage]
    with (store/coverage).open(encoding='utf-8-sig',newline='') as src:
        previous={r['block']:int(r['distinct_50m_dry_samples']) for r in csv.DictReader(src) if r['block'] in pub['physical_blocks']}
    q=lambda v:list(map(float,np.percentile(v,[0,10,50,90,100])))
    write(args.out/'CHECK.json',dict(status='PASS',release=pub['release']['manifest'],vrt=pub['vrt'],source_grade_stage=[float(stage[0]),0.],
         areas=pub['areas'],physical_blocks=pub['physical_blocks'],verified_tiles=pub['tiles'],fine_channel_to_its_sea=int(channel.sum()),
         all_dry_drain_to_measured_wet=int(dry.sum()),direct_bank_to_water_receivers=face_count,direct_water_to_sea_receivers=outfaces,
         lake_to_channel_shared_faces=donors,measured_route_length_km=float(s[b]/1000),lake_and_sea_witness_distances_m=[float(-s[0]),float(s[-1]-s[b])],
         dense_wet_path_samples=len(ten),diagonal_side_tests=2*len(corner),greatest_center_stage_error_m=float(d.max()),greatest_center_bed_error_m=float(error.max()),
         measured_width_stations=len(sizes),width_percentiles_0_10_50_90_100_m=q(sizes),measured_median_axis_depth_m=float(np.median(wa[:,ci]-zz[:,ci])),
         actual_regional_dry_ties=ties,old_water_or_land_overlap=0,earlier_catalog_dry_by_block=previous,
         cargo_verified_bounds_yxyx=[float(ymn),float(xmin),float(ymx),float(xmax)],cargo_native_coordinate_files=len(covered),
         other_inland_packet_keys=otherkeys,retained_cargo_station_controls=cargo['independently_checked_stations'],
         retained_cargo_lane_m=cargo['two_ship_clear_width_m'],retained_cargo_min_depth_m=cargo['route_min_depth_m'],
         registry=declared.record()['registry_sha256']))


if __name__=='__main__':dispatch(main)
