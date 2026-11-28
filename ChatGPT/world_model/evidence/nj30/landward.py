"""Build measured north/south ground on the existing alongshore grade and real marine outlets."""
import hashlib
import math
import os
from pathlib import Path
import sys

import numpy as np
import cearoi_metric_v1 as planet
import l3_plains_stage_v153 as plains
from world_model.district_carver import LEVEL_PLAIN_FORM
from world_model.lp_plain_catchment import check_routes
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from survey import EV,POLICY,save
from drain import repair

sys.path.insert(0,str(EV/'dl29'))
from residual import forms
from terrain import measured,profile


def axes(f, edge_lat, north, start, stop):
    first=start if north else stop
    height=stop-start+1
    top=edge_lat+(-1 if north else 1)*first*f['dlat_deg']
    frame=dict(f,H=height,lat_n=float(top+f['dlat_deg']/2))
    lat=top-np.arange(height)*f['dlat_deg']
    dx=f['dlon_deg']*1000*planet.KM_PER_DEG*np.cos(np.radians(lat))
    assert 0<dx.min() and dx.max()<=50.000001
    return frame,lat,dx


def grade(edge,dy,n):
    alongshore=np.linspace(.998,1.002,len(edge))
    rise=dy*.00006*alongshore
    return (edge[None,:]+np.arange(n+1)[:,None]*rise[None,:]).astype(np.float32),rise


def fit_panel(base, frame, dy, dx, north, profile, key, start, variation):
    margin=np.zeros(base.shape,bool)
    margin[:,[0,-1]]=True
    margin[[0,1,-2,-1],:]=True
    receiving=np.zeros_like(margin)
    receiving[0 if north else -1,:]=True
    typ=profile['typical_values']
    limits=profile['referee_ranges']
    settings=dict(form=LEVEL_PLAIN_FORM,raise_relief_factor=2.,max_lower_m=1.55*typ['relief_1km_mw_m'])
    seed=int.from_bytes(hashlib.sha256(f'{key}/{start}/{variation}'.encode()).digest()[:4],'little')%2147483647
    z,_,rep=plains.carve_reference_district_network_first_form(base.copy(),np.zeros_like(margin),margin,receiving,
        typ,metric_frame=frame,spacing_m=50.,seed=seed,enabled=True,taper_m=1000.,construction=settings)
    assert rep['component_drainage_pass'] and np.array_equal(z[margin],base[margin])
    maxrise=2*typ['relief_1km_mw_m']
    def candidates():
        yield z,{}
        yield from forms(z,margin,base,receiving,dy,dx,maxrise)
    for candidate,form in candidates():
        values,bad=measured(candidate,np.zeros_like(margin),frame,limits)
        if bad:
            continue
        actual,changes=repair(candidate,margin,receiving,dy,dx,vertical=True)
        if np.max(actual-base)>maxrise+1e-5:
            continue
        if changes['raises']:
            values,bad=measured(actual,np.zeros_like(margin),frame,limits)
        if not bad:
            return actual,dict(seed=seed,fit=form,measures=values,drainage_repair=changes)
    raise ValueError(('shape',bad,values))


def build(contact,out,variation=0):
    root=Path(os.environ['CEAROI_ROOT'])
    box=contact['owner_box']
    declared.require_inside('lp',box,root=root)
    source=contact['source']
    store=Path(load_json(POLICY)['destination'])
    old=store/source['receiver_and_restart']
    assert file_identity(old)==source['packet_identity']
    with np.load(old) as q:
        land,water,rec,olat,lon=[q[k] for k in ('land_height_m','water_surface_m','receiver','latitude','longitude')]
    f=source['frame']
    shore=source['shore']
    assert shore in ('N','S')
    north=shore=='N'
    edge=land[-1 if north else 0]
    edge_lat=olat[-1 if north else 0]
    n=contact['inland_native_rows']*source['subdivision_yx'][0]
    oh,w=land.shape
    dy=f['dlat_deg']*planet.KM_PER_DEG*1000
    assert 0<dy<=50.000001
    base,rise=grade(edge,dy,n)
    assert np.max(np.abs(edge-land[-2 if north else 1]-rise))<3e-7
    pro=profile()
    sample_key='inland-'+source['block'].replace('/','-')+'-'+contact['id']
    maxlen=min(200,max(80,250000//w-1))
    cuts=np.rint(np.linspace(0,n,math.ceil(n/maxlen)+1)).astype(int)
    assert min(np.diff(cuts))>=70
    final=np.full(base.shape,np.nan)
    panels=[]
    for begin,end in zip(cuts[:-1],cuts[1:]):
        l,r=int(begin),int(end)
        raw=base[l:r+1]
        raw=raw if north else raw[::-1]
        frame,_,dx=axes(f,edge_lat,north,l,r)
        z,row=fit_panel(raw,frame,dy,dx,north,pro,sample_key,l,variation)
        logical=z if north else z[::-1]
        part=final[l:r+1]
        same=np.isfinite(part)
        assert np.array_equal(part[same],logical[same])
        part[:]=logical
        panels.append(dict(rows_from_coast=[l,r],**row))
    assert np.isfinite(final).all() and np.array_equal(final[0],edge)
    new=final[1:] if north else final[:0:-1]
    frame,lat,dx=axes(f,edge_lat,north,1,n)
    values,bad=measured(new,np.zeros_like(new,bool),frame,pro['referee_ranges'])
    if bad:
        raise ValueError(('shape',bad,values))
    oldz=np.where(np.isfinite(land),land,water)
    joined=np.vstack([oldz,new] if north else [new,oldz])
    latj=np.r_[olat,lat] if north else np.r_[lat,olat]
    np.testing.assert_allclose(np.diff(latj),-f['dlat_deg'],atol=2e-12,rtol=0)
    dxj=f['dlon_deg']*planet.KM_PER_DEG*1000*np.cos(np.radians(latj))
    startold,startnew=(0,oh) if north else (n,0)
    original=np.s_[startold:startold+oh,:]
    added=np.s_[startnew:startnew+n,:]
    wet=np.zeros(joined.shape,bool)
    wet[original]=np.isfinite(water)
    allrec,routes=check_routes(joined,~wet,wet,dy,dxj)
    assert routes['raw_sinks']==0 and routes['all_reach_sea'],routes
    assert np.array_equal(allrec[original],np.where(rec>=0,rec+startold*w,-1))
    ids=np.arange(joined.size).reshape(joined.shape)
    dest=np.where(wet,ids,allrec).ravel()
    for _ in range(joined.size.bit_length()):
        dest=dest[dest]
    end=dest.reshape(joined.shape)[added]
    terminals=end-startold*w
    assert (terminals>=0).all() and (terminals<water.size).all() and (water.flat[terminals]==0).all()
    rr,cc=np.divmod(allrec[added],w)
    crossing=(rr>=startold)&(rr<startold+oh)
    assert crossing.any() and not np.any(crossing[1:] if north else crossing[:-1])
    key=out/'INLAND.npz'
    np.savez_compressed(key,land_height_m=new,water_surface_m=np.full_like(new,np.nan),latitude=lat,longitude=lon,
        receiver_in_join=allrec[added],receiver_delta_row=(rr-np.arange(startnew,startnew+n)[:,None]).astype(np.int8),
        receiver_delta_col=(cc-np.arange(w)[None,:]).astype(np.int8),marine_destination_in_coast=terminals.astype(np.int32),
        inherited_edge_m=edge,shared_inland_panel_rows=cuts[1:-1])
    save(out/'BUILD.json',dict(id=sample_key,source=source,owner_box=box,frame=frame,
        joined_frame=dict(f,H=oh+n,lat_n=float(latj[0]+f['dlat_deg']/2)),block=source['block'],district=source['district'],
        subdivision_yx=source['subdivision_yx'],source_start_row=startold,new_start_row=startnew,
        panels=panels,variation=variation,metrics=values,routes=routes,crossing_edges=int(crossing.sum()),
        marine_destinations=len(np.unique(terminals)),new_dry_samples=int(new.size),area_km2=float(w*dx.sum()*dy/1e6),
        grade_m_per_km=.060,alongshore_grade_multiplier=[.998,1.002],packet=file_identity(key),
        seam_samples=w,additional_shared_panel_samples=w*(len(cuts)-2),registration_sha256=declared.record()['registry_sha256']))

