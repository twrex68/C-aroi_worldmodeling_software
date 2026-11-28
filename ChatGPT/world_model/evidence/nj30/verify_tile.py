"""Recompute geometric registration, D-113 measures and complete raw drainage in geographic row order."""
import os
from pathlib import Path
import numpy as np
import cearoi_metric_v1 as planet
from cearoi_native_geom_v1 import NativeTransform
from world_model.district_carver import LEVEL_PLAIN_PROFILE,LEVEL_PLAIN_PROFILE_SHA256
from world_model.district_descriptors_v5 import generated_metric_summary
from world_model.lp_river_meanders import TRANSFORM,TRANSFORM_SHA
from world_model.lp_terrain_bindings import checked_sha
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from survey import ROUND,POLICY


def measure(z,f,ranges):
    core=np.ones(z.shape,bool)
    core[:21]=core[-21:]=False
    core[:,:21]=core[:,-21:]=False
    vals=generated_metric_summary(z,core,f)['metrics']
    assert all(lo<=vals[k]<=hi for k,(lo,hi) in ranges.items())
    return {k:vals[k] for k in ranges}


def check_tile(directory,native,signed):
    root=Path(os.environ['CEAROI_ROOT'])
    b=load_json(directory/'BUILD.json')
    box=b['owner_box']
    declared.require_inside('lp',box,root=root)
    src=b['source']
    store=Path(load_json(POLICY)['destination'])
    receipt=store/'releases'/src['release']
    assert file_identity(receipt)==src['release_identity']
    leased=load_json(receipt)['files']
    old=store/src['receiver_and_restart']
    packet=directory/'INLAND.npz'
    assert file_identity(old)==leased[src['receiver_and_restart']]==src['packet_identity']
    assert file_identity(packet)==b['packet']
    with np.load(old) as r, np.load(packet) as q:
        oldz,oldw,oldr,oldlat,oldlon=[r[k] for k in ('land_height_m','water_surface_m','receiver','latitude','longitude')]
        land,water,lat,lon=[q[k] for k in ('land_height_m','water_surface_m','latitude','longitude')]
        yr,xr,links,ends,edge=[q[k] for k in ('receiver_delta_row','receiver_delta_col','receiver_in_join','marine_destination_in_coast','inherited_edge_m')]
    h,w=land.shape
    oh=oldz.shape[0]
    f=b['frame']
    assert np.all(np.isfinite(land)&(land>0)) and np.isnan(water).all() and np.array_equal(lon,oldlon)
    north=src['shore']=='N'
    oldstart,newstart=(0,oh) if north else (h,0)
    assert [oldstart,newstart]==[b['source_start_row'],b['new_start_row']]
    assert np.array_equal(edge,oldz[-1 if north else 0])
    assert (src['native_bbox'][2]==box[0] if north else box[2]==src['native_bbox'][0])
    joined_lat=np.r_[oldlat,lat] if north else np.r_[lat,oldlat]
    np.testing.assert_allclose(np.diff(joined_lat),-f['dlat_deg'],atol=2e-12,rtol=0)
    np.testing.assert_allclose(lat,f['lat_n']-(.5+np.arange(h))*f['dlat_deg'],atol=2e-12,rtol=0)
    np.testing.assert_allclose(lon,f['lon_w']+(.5+np.arange(w))*f['dlon_deg'],atol=2e-12,rtol=0)
    checked_sha(root/TRANSFORM,TRANSFORM_SHA)
    tr=NativeTransform.from_json(root/TRANSFORM)
    a,l,c,d=box
    ref=tr.latlon(a,l)
    nxt=tr.latlon(a+1,l+1)
    iy=np.floor((lat-ref[0])/(nxt[0]-ref[0])+a+.5).astype(int)
    ix=np.floor((lon-ref[1])/(nxt[1]-ref[1])+l+.5).astype(int)
    sy,sx=b['subdivision_yx']
    assert np.array_equal(iy,np.repeat(np.arange(a,c),sy)) and np.array_equal(ix,np.repeat(np.arange(l,d),sx))
    y0,x0,mask=signed[b['block']]
    assert mask[a-y0:c-y0,l-x0:d-x0].all() and (native[0][a:c,l:d]==12).all() and (native[1][a:c,l:d]==0).all()
    dy=f['dlat_deg']*planet.KM_PER_DEG*1000
    dx=f['dlon_deg']*planet.KM_PER_DEG*1000*np.cos(np.radians(joined_lat))
    assert 0<dy<=50.000001 and 0<dx.min()<=dx.max()<=50.000001
    logical=land if north else land[::-1]
    base=(edge+np.arange(1,h+1)[:,None]*(dy*.00006*np.linspace(.998,1.002,w))).astype(np.float32)
    assert np.array_equal(logical[:,[0,-1]],base[:,[0,-1]])
    assert np.array_equal(logical[[0,-1]],base[[0,-1]])
    oldsl=np.s_[oldstart:oldstart+oh,:]
    newsl=np.s_[newstart:newstart+h,:]
    z=np.empty((oh+h,w),float)
    z[oldsl]=np.where(np.isfinite(oldz),oldz,oldw)
    z[newsl]=land
    wet=np.zeros_like(z,bool)
    wet[oldsl]=np.isfinite(oldw)
    pad=np.pad(z,1,constant_values=np.nan)
    ids=np.arange(z.size).reshape(z.shape)
    best=np.zeros(z.shape)
    rec=ids.copy()
    for vy,vx in ((-1,0),(0,-1),(0,1),(1,0),(-1,-1),(-1,1),(1,-1),(1,1)):
        diff=z-pad[1+vy:1+vy+len(z),1+vx:1+vx+w]
        grade=diff/np.sqrt((dy*vy)**2+(dx[:,None]*vx)**2)
        take=(~wet)&(grade>best)
        rec[take]=ids[take]+vy*w+vx
        best[take]=grade[take]
    assert (best[~wet]>0).all()
    assert np.array_equal(rec[oldsl],np.where(wet[oldsl],ids[oldsl],oldr+oldstart*w))
    assert np.array_equal(links,rec[newsl])
    ry,rx=np.divmod(rec[newsl],w)
    assert np.array_equal(ry-np.arange(newstart,newstart+h)[:,None],yr)
    assert np.array_equal(rx-np.arange(w),xr)
    original=rec.ravel()
    for _ in range(z.size.bit_length()):
        original=original[original]
    assert wet.ravel()[original].all()
    destination=original.reshape(z.shape)[newsl]-oldstart*w
    assert np.array_equal(destination,ends) and np.all(oldw.ravel()[ends]==0)
    crossing=(ry>=oldstart)&(ry<oldstart+oh)
    assert crossing.any() and not np.any(crossing[1:] if north else crossing[:-1])
    prof=ROUND.parents[3]/LEVEL_PLAIN_PROFILE
    checked_sha(prof,LEVEL_PLAIN_PROFILE_SHA256)
    pro=load_json(prof)
    assert np.max(logical-base)<=2*pro['typical_values']['relief_1km_mw_m']+1e-5
    assert measure(land,f,pro['referee_ranges'])==b['metrics']
    panelz=np.vstack([edge,logical])
    for row in b['panels']:
        first,last=row['rows_from_coast']
        zpart=panelz[first:last+1]
        highest=oldlat[-1] - first*f['dlat_deg'] if north else oldlat[0] + last*f['dlat_deg']
        fr=dict(f,H=last-first+1,lat_n=float(highest+f['dlat_deg']/2))
        assert np.array_equal(panelz[last],base[last-1])
        assert row['measures']==measure(zpart if north else zpart[::-1],fr,pro['referee_ranges'])
    return dict(status='PASS',build=file_identity(directory/'BUILD.json'),packet=b['packet'],new_samples=land.size,
        distinct_new_area_km2=float(w*dx[newstart:newstart+h].sum()*dy/1e6),native_bbox=box,
        interface_samples=w,panel_tests=len(b['panels']),mapped_dry_edge_crossings=int(crossing.sum()),
        exact_retained_receiver_samples=oldr.size,downstream_marine_outlets=len(np.unique(ends)),
        joint_raw_samples=z.size,measures=b['metrics'],all_paths_end_at_fixed_marine_stage_m=0,pitch_m=[min(float(dx.min()),dy),max(float(dx.max()),dy)])

