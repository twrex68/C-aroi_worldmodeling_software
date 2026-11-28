"""Attach independently carved D-113 land to a committed landward face and route the joined elevations."""
import argparse
import hashlib
import os
from pathlib import Path
import sys
import traceback
import numpy as np
import cearoi_metric_v1 as planet
import l3_plains_stage_v153 as plains
from world_model.district_carver import LEVEL_PLAIN_FORM
from world_model.lp_plain_catchment import raw_receivers,check_routes
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from survey import ROUND as HERE,EV,POLICY,save
sys.path.insert(0,str(EV/'dl29'))
from terrain import profile,measured
from residual import forms
from drain import repair

def remap(old,oldwidth,newwidth):
    return np.where(old>=0,old//oldwidth*newwidth+old%oldwidth,-1)

def run(out,*,contact_record=None,inland_first=False):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    contact=load_json(contact_record or HERE/'census_r1/out/CONTACT.json')
    assert contact['status']=='READY',contact['stopping']
    source=contact['source'];box=contact['owner_box'];declared.require_inside('lp',box,root=root)
    store=Path(load_json(POLICY)['destination']);sp=store/source['receiver_and_restart']
    assert file_identity(sp)==source['packet_identity']
    with np.load(sp) as orig:
        land,water,rec,lat,lon=[orig[k] for k in ('land_height_m','water_surface_m','receiver','latitude','longitude')]
    assert source['shore']=='W', 'This constructor joins an eastward extension to its west-facing coastal receiver'
    h,oldw=land.shape
    sub=source['subdivision_yx'][1];n=contact['inland_native_columns']*sub
    f=source['frame'];dy=f['dlat_deg']*1000*planet.KM_PER_DEG
    dx=f['dlon_deg']*1000*planet.KM_PER_DEG*np.cos(np.radians(lat))
    edge=land[:,-1];assert np.isfinite(edge).all() and np.all(land[:,-2]<edge)
    raw=np.where(np.isfinite(land),land,water)
    base=(edge[:,None]+np.arange(n+1)[None,:]*dx[:,None]*.00006).astype(np.float32)
    assert np.array_equal(base[:,0],edge)
    sig=source['packet_identity']['sha256']
    prof=profile();typ=prof['typical_values'];ranges=prof['referee_ranges']
    settings=dict(form=LEVEL_PLAIN_FORM,raise_relief_factor=2.,max_lower_m=1.55*typ['relief_1km_mw_m'])
    # Balance the two inland panels. The geographical rows and shared columns are identical.
    parts=max(1,int(np.ceil(n/200)))
    cuts=np.rint(np.linspace(0,n,parts+1)).astype(int)
    final=np.full(base.shape,np.nan);fixed=np.zeros(base.shape,bool);panels=[]
    key=f"inland-{source['block'].replace('/','-')}-{contact['id']}"
    strips=list(zip(cuts[:-1],cuts[1:]))
    for start,stop in reversed(strips) if inland_first else strips:
        start,stop=int(start),int(stop);sl=np.s_[:,start:stop+1];base_part=base[sl].copy()
        fr=dict(f,W=stop-start+1,lon_w=f['lon_w']+(oldw-1+start)*f['dlon_deg'])
        margin=np.zeros(base_part.shape,bool);margin[[0,-1]]=True;margin[:,[0,1,-1,-2]]=True
        receive=np.zeros_like(margin);receive[:,0]=True
        seed=int.from_bytes(hashlib.sha256(f'{key}/{start}'.encode()).digest()[:4],'little')%2147483647
        z,_,report=plains.carve_reference_district_network_first_form(base_part,np.zeros_like(margin),margin,receive,
            typ,metric_frame=fr,spacing_m=50.,seed=seed,taper_m=1000.,enabled=True,construction=settings)
        assert report['component_drainage_pass'] and np.array_equal(z[margin],base_part[margin])
        fit={};vals,bad=measured(z,np.zeros_like(margin),fr,ranges)
        if bad:
            for zo,fit in forms(z,margin,base_part,receive,dy,dx,2*typ['relief_1km_mw_m']):
                vals,bad=measured(zo,np.zeros_like(margin),fr,ranges)
                if not bad:
                    z=zo;break
            assert not bad,(bad,vals)
        z,repair_report=repair(z,margin,receive,dy,dx)
        vals,bad=measured(z,np.zeros_like(margin),fr,ranges)
        assert not bad,(bad,vals)
        assert np.max(z-base_part)<=2*typ['relief_1km_mw_m']+1e-5
        known=np.isfinite(final[sl]);assert np.array_equal(final[sl][known],z[known])
        final[sl]=z;fixed[sl]|=margin
        panels.append(dict(columns=[start,stop],measures=vals,seed=seed,fit=fit,physical_drainage_repair=repair_report))
    panels.sort(key=lambda row:row['columns'][0])
    assert np.array_equal(final[fixed],base[fixed]) and np.array_equal(edge,final[:,0])
    joined=np.concatenate([raw,final[:,1:]],axis=1);wet=np.zeros_like(joined,bool);wet[:,:oldw]=np.isfinite(water)
    allr,routes=check_routes(joined,~wet,wet,dy,dx)
    assert routes['raw_sinks']==0 and routes['all_reach_sea']
    assert np.array_equal(allr[:,:oldw],remap(rec,oldw,joined.shape[1])), 'Original receiver changed'
    mask=np.zeros_like(joined,bool);mask[:,oldw:]=True
    original=np.arange(joined.size).reshape(joined.shape)
    dest=np.where(wet,original,allr).ravel()
    crossings=mask&(allr>=0)&(allr%joined.shape[1]<oldw)
    assert crossings.any() and not np.any(crossings[:,oldw+1:])
    for _ in range(joined.size.bit_length()):dest=dest[dest]
    assert wet.ravel()[dest[mask.ravel()]].all()
    new=final[:,1:];frame=dict(f,W=n,lon_w=f['lon_w']+oldw*f['dlon_deg'])
    v,bad=measured(new,np.zeros_like(new,bool),frame,ranges);assert not bad,(bad,v)
    lonnew=lon[-1]+np.arange(1,n+1)*f['dlon_deg']
    target_r, target_c=np.divmod(allr[:,oldw:],joined.shape[1])
    framej=dict(f,W=joined.shape[1])
    path=out/'INLAND.npz'
    np.savez_compressed(path,land_height_m=new,water_surface_m=np.full_like(new,np.nan),latitude=lat,longitude=lonnew,
        receiver_in_join=allr[:,oldw:],receiver_delta_row=(target_r-np.arange(h)[:,None]).astype(np.int8),
        receiver_delta_col=(target_c-(oldw+np.arange(n)[None,:])).astype(np.int8),
        inherited_edge_m=edge,shared_inland_panel_columns=cuts[1:-1],
        marine_destination_in_coast=(dest.reshape(joined.shape)[:,oldw:]//joined.shape[1]*oldw+
             dest.reshape(joined.shape)[:,oldw:]%joined.shape[1]).astype(np.int32))
    save(out/'BUILD.json',dict(id=key,source=source,owner_box=box,block=source['block'],district=source['district'],
        frame=frame,joined_frame=framej,source_width=oldw,panels=panels,subdivision_yx=source['subdivision_yx'],
        new_dry_samples=new.size,area_km2=float(n*dx.sum()*dy/1e6),seam_samples=h,
        additional_shared_panel_samples=(parts-1)*h,metrics=v,source_receivers_bit_exact=True,
        routes=routes,crossing_edges=int(crossings.sum()),marine_destinations=len(np.unique(dest[mask.ravel()])),
        upstream_range_m=[float(new.min()),float(new.max())],packet=file_identity(path),
        grade_m_per_km=.06,registration_sha256=declared.record()['registry_sha256']))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True)
    a,_=p.parse_known_args();a.out.mkdir(exist_ok=True,parents=True)
    try:run(a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
