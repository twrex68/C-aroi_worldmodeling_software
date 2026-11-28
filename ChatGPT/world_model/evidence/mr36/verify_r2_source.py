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
DEST='southern-lake-fed-rivers/ink-06-07-v1'


def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    store=Path(load_json(POLICY)['destination']);pub=load_json(sorted(HERE.glob('export_r*/out/PUBLISHED.json'))[-1])
    DEST=pub['vrt'].split('/',1)[1].rsplit('/',1)[0]
    ix=store/pub['release']['manifest'];assert file_identity(ix)['sha256']==pub['release']['sha256']
    catalog=load_json(ix)
    for name,identity in catalog['files'].items():assert file_identity(store/name)==identity
    count=[];arrays={k:[] for k in ['coords','ground_or_bed_m','stage_m','bank_regional_tie','lake_wet']}
    for i in (0,1):
        with np.load(store/f'restart/{DEST}/terrain-{i}.npz') as f:
            for key in arrays:arrays[key].append(f[key])
            count.extend([i]*len(f['coords']));div=f['subdivisions'];trans=f['transform']
    p,z,w,tie,lakewet=[np.concatenate(arrays[key]) for key in arrays];del arrays
    branch=np.asarray(count,np.uint8)
    with np.load(store/f'drainage/{DEST}/receivers.npz') as f:
        np.testing.assert_equal(p,f['coords']);np.testing.assert_equal(branch,f['branch'])
        wc=f['channel_to_lake'];bc=f['bank_to_water'];moves=f['moves']
    grid=load_json(store/f'restart/{DEST}/geometry.json')
    sy,sx=div;lo=p.min(axis=0);hi=p.max(axis=0)+1;lookup=np.full(hi-lo+2,-1,np.int32)
    ids=p-lo+1;lookup[tuple(ids.T)]=np.arange(len(p))
    wet=np.isfinite(w);dry=np.isfinite(z)&~wet;channel=wet&~lakewet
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
    lake_inflows=trace(wc,w,channel,lakewet)
    bank_outflows=trace(bc,combined,dry,wet)
    assert bank_outflows and lake_inflows
    def get(points):
        g=np.floor((points-lo+.5)*div).astype(int)
        node=g//div
        safe=(node>=0).all(axis=1)&(node<hi-lo).all(axis=1)
        out=np.full(len(node),-1,np.int32);out[safe]=lookup[node[safe,0]+1,node[safe,1]+1]
        hit=out>=0;level=np.full(len(g),np.nan);ground=np.full(len(g),np.nan);idx=(out[hit],g[hit,0]%sy,g[hit,1]%sx)
        level[hit]=w[idx];ground[hit]=z[idx]
        return g,level,ground
    src=load_json(store/f'drainage/{DEST}/headwater-controls.json')
    fitted=store/f'drainage/{DEST}/fitted-grade.npz'
    EDGES=[entry['edge'] for entry in src['controls']]
    assert EDGES==['ink-06-e01','ink-07-e01']
    river_stats={}
    with np.load(fitted) as f:
        for i,label in enumerate(EDGES):
            line=f['yx'+str(i)];s=f['station'+str(i)];stage=f['stage'+str(i)];floor=f['thalweg'+str(i)]
            scale=f['scale'+str(i)];b=int(f['shore_id'+str(i)])
            source_freeboard=float(src['controls'][i]['source_bare_ground_m']-stage[0])
            assert abs(source_freeboard-27.7)<1.e-8 and stage[-1]==pub['true_lake_stage_m']
            maximum_grade=float(np.max(-np.diff(stage[:b+1])/np.diff(s[:b+1]))*1000)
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
            assert observed[-1]==stage[-1] and abs(observed[0]-stage[0])<.6
            assert d.max()<max(.10,maximum_grade*.075) and error.max()<max(.22,maximum_grade*.085),(i,d.max(),error.max(),maximum_grade)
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
            river_stats[label]=dict(dry=int(dry[branch==i].sum()),open_water_to_lake=int(channel[branch==i].sum()),lake_stage_m=float(stage[-1]),
                measured_source_stage_m=float(observed[0]),registered_source_bare_ground_m=src['controls'][i]['source_bare_ground_m'],
                length_km=float(s[b]/1000),dense_connected_axis_samples=len(ten),maximum_axis_stage_error_m=float(d.max()),
                maximum_bed_error_m=float(error.max()),maximum_source_grade_m_km=maximum_grade,n_sections=len(sizes),
                section_width_range_m=np.percentile(sizes,[0,50,100]).tolist(),median_axis_depth_m=float(np.median(wa[:,ci]-zz[:,ci])))
    # Independently join each published lakeward witness to the previously graded
    # outlet on native registered lake cells. Keep this native reservoir reach
    # separate from the physical 50 m cells checked above.
    from collections import deque
    # Read the same signed geographical partition directly in the independent GIS interpreter.
    contact=load_json(store/'drainage/southern-lake-drawn-river/ink-10-v2/ring-datum.json')
    assert contact['measurement']['lake_stage_m']==pub['true_lake_stage_m']
    previous=np.array(contact['source_ports']['lake_witness_yx'])
    with np.load(store/f'drainage/{DEST}/authored-contacts.npz') as f:ports=np.vstack([f['port0'],f['port1'],previous])
    lo2=ports.min(axis=0)-96;hi2=ports.max(axis=0)+97;native_box=[*lo2.tolist(),*hi2.tolist()]
    declared.require_inside('lp',native_box,root=root)
    partition=root/'v3_new_world/modeling/intermediates/rf1/partition_20260924_v17d_lp/lp_partition.npz'
    assert file_identity(partition)['sha256']=='6c1a2c01bce5cd41e06374ed5f52843feb4af416e8b450ce0fa4fa474ad10ab1'
    region=np.s_[lo2[0]:hi2[0],lo2[1]:hi2[1]]
    with np.load(partition) as f:cls=f['cls'][region].copy();lid=f['lake_id'][region].copy()
    body=(cls==2)&(lid==4);travel=np.full(body.shape,-1,np.int32)
    finish=tuple(previous-lo2);assert body[finish];travel[finish]=0;queue=deque([finish])
    while queue:
        a,c=queue.popleft()
        for r,t in ((a-1,c),(a+1,c),(a,c-1),(a,c+1)):
            if 0<=r<body.shape[0] and 0<=t<body.shape[1] and body[r,t] and travel[r,t]<0:
                travel[r,t]=travel[a,c]+1;queue.append((r,t))
    lake_steps=travel[tuple((ports[:2]-lo2).T)]
    assert (lake_steps>0).all()
    with np.load(store/f'drainage/{DEST}/regional-ground.npz') as f:ground=f['ground'];bbox=f['bbox']
    ties=0
    for k in np.flatnonzero(tie.any(axis=(1,2))):
        rr,cc=np.where(tie[k]);yx=(p[k]-bbox[:2])[:,None]+np.array([(rr-sy//2)/sy,(cc-sx//2)/sx])
        np.testing.assert_allclose(z[k,rr,cc],ndimage.map_coordinates(ground,yx,order=1,mode='nearest'),atol=1.e-10,rtol=0)
        ties+=len(rr)
    write(args.out/'CHECK.json',dict(status='PASS',release=pub['release']['manifest'],source=pub['vrt'],edges=river_stats,
        exact_source_regional_bank_ties=ties,all_dry_receiver_paths=int(dry.sum()),all_fluid_paths_to_lake=int(channel.sum()),
        native_lake_to_previous_outlet=dict(partition_lake_id=4,ports_yx=ports.tolist(),face_connected_native_steps=lake_steps.tolist()),
        direct_lake_receivers=lake_inflows,direct_bank_receivers=bank_outflows,total=pub['areas'],blocks=pub['physical_blocks'],
        registry=declared.record()['registry_sha256']))

if __name__=='__main__':dispatch(main)
