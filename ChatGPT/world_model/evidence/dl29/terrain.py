"""Native-footprint D-113 coastal plain production with shared panel heights."""
import hashlib
import math
from pathlib import Path
import numpy as np
import cearoi_metric_v1 as planet
import l3_plains_stage_v153 as plains
from cearoi_native_geom_v1 import NativeTransform
from world_model.district_carver import LEVEL_PLAIN_FORM, LEVEL_PLAIN_PROFILE, LEVEL_PLAIN_PROFILE_SHA256
from world_model.district_descriptors_v5 import generated_metric_summary
from world_model.lp_plain_catchment import check_routes
from world_model.lp_river_meanders import TRANSFORM,TRANSFORM_SHA
from world_model.lp_terrain_bindings import checked_sha
from world_model.obligations import declared
from world_model.safe_io import load_json

HERE=Path(__file__).resolve().parent
PLAN=HERE/'census_r1/out/TILES.json'
ROOT=HERE.parents[3]
PROFILE=ROOT/LEVEL_PLAIN_PROFILE

def profile():
    checked_sha(PROFILE,LEVEL_PLAIN_PROFILE_SHA256)
    return load_json(PROFILE)

def axes(tile):
    a=tile['normal_native'];lo=tile['tangent_start'];hi=tile['tangent_stop'];depth=tile['depth_native']
    sy,sx=tile['subdivision_yx']
    coast=tile['shore'];vertical=coast in 'NS'
    dn,dt=(sy,sx) if vertical else (sx,sy)
    if coast in 'NW':
        normal=a-.5+(np.arange(-1,depth*dn)+.5)/dn
    else:
        normal=a-depth+.5+(np.arange(depth*dn+1)+.5)/dn
    tangent=lo-.5+(np.arange((hi-lo)*dt)+.5)/dt
    return (normal,tangent) if vertical else (tangent,normal)

def geometry(tile,tr):
    y,x=axes(tile);h,w=len(y),len(x)
    lat,lon=tr.latlon(y,x[0])[0],tr.latlon(y[0],x)[1]
    dlat=float((lat[0]-lat[-1])/(h-1))
    dlon=float((lon[-1]-lon[0])/(w-1))
    assert dlat>0 and dlon>0 and [h,w]==tile['shape']
    f=dict(H=h,W=w,lat_n=float(lat[0]+dlat/2),lon_w=float(lon[0]-dlon/2),dlat_deg=dlat,dlon_deg=dlon)
    dy=dlat*planet.KM_PER_DEG*1000
    dx=dlon*planet.KM_PER_DEG*1000*np.cos(np.radians(lat))
    assert 0<dy<=50.0000001 and np.all((dx>0)&(dx<=50.0000001))
    shore=tile['shore'];wet=np.zeros((h,w),bool)
    if shore in 'NS':
        order=np.arange(h) if shore=='N' else np.arange(h-1,-1,-1)
        wet[order[0],:]=True
        # A gently oblique fall gives every fixed alongshore margin its
        # own strict descent to the seaward side of the regional frontage.
        grade=np.maximum(order-.5,0)[:,None]*dy*np.linspace(.998,1.002,w)[None,:]
    else:
        order=np.arange(w) if shore=='W' else np.arange(w-1,-1,-1)
        wet[:,order[0]]=True
        grade=np.maximum(order-.5,0)[None,:]*dx[:,None]
    return f,lat,lon,dy,dx,(grade*.00006).astype(np.float32),wet

def measured(z,wet,frame,ranges):
    core=~wet.copy()
    core[:21]=core[-21:]=False;core[:,:21]=core[:,-21:]=False
    metrics=generated_metric_summary(z,core,frame)['metrics']
    values={k:metrics[k] for k in ranges}
    bad=[k for k,v in values.items() if v is None or not np.isfinite(v) or not ranges[k][0]<=v<=ranges[k][1]]
    return values,bad

def build(root,tile,tr,prof,repair_shape=False):
    declared.require_inside('lp',tile['native_bbox'],root=root)
    f,lat,lon,dy,dx,base,wet=geometry(tile,tr)
    coast=tile['shore'];axis=1 if coast in 'NS' else 0
    n=base.shape[axis]
    cuts=np.rint(np.linspace(0,n-1,math.ceil((n-1)/240)+1)).astype(int)
    surface=np.full(base.shape,np.nan,np.float64)
    fixed=np.zeros(base.shape,bool)
    typical=prof['typical_values']
    settings=dict(form=LEVEL_PLAIN_FORM,raise_relief_factor=2.,max_lower_m=1.55*typical['relief_1km_mw_m'])
    for l,r in zip(cuts[:-1],cuts[1:]):
        l,r=int(l),int(r)
        s=(slice(None),slice(l,r+1)) if axis==1 else (slice(l,r+1),slice(None))
        h,w=base[s].shape
        fr=dict(f,H=h,W=w,lat_n=f['lat_n']-(l*f['dlat_deg'] if axis==0 else 0),
                lon_w=f['lon_w']+(l*f['dlon_deg'] if axis==1 else 0))
        edge=np.zeros((h,w),bool);edge[[0,-1]]=True;edge[:,[0,-1]]=True
        # A full fixed contour on a north/south-facing landward edge needs
        # one immediate inward row at its prescribed lower grade to drain.
        if coast=='N':edge[-2,:]=True
        if coast=='S':edge[1,:]=True
        if coast=='W':edge[:,-2]=True
        if coast=='E':edge[:,1]=True
        seed=int.from_bytes(hashlib.sha256(f"{tile['id']}:{l}".encode()).digest()[:4],'little')%2147483647
        z,_,rep=plains.carve_reference_district_network_first_form(base[s].copy(),np.zeros_like(edge),edge,
            wet[s].copy(),typical,metric_frame=fr,spacing_m=50.,seed=seed,enabled=True,taper_m=1000.,construction=settings)
        assert rep['component_drainage_pass'],(rep['raw_interior_terminals'],rep['raw_edges_downhill'],
            rep['constructor']['drains_by_construction'])
        assert np.array_equal(z[edge],base[s][edge])
        known=np.isfinite(surface[s])
        assert np.array_equal(surface[s][known],z[known]), 'Shared panel height mismatch'
        surface[s]=z;fixed[s]|=edge
    assert np.isfinite(surface).all() and np.array_equal(surface[fixed],base[fixed]) and (surface[~wet]>0).all()
    ranges=prof['referee_ranges']
    original=surface
    knee=float(surface[fixed].max())
    fit={}
    for share in (1.,.94,.86,.78,.70,1.08,1.18):
        z=original if share==1 else np.where(original>knee,knee+share*(original-knee),original)
        metrics,bad=measured(z,wet,f,ranges)
        if np.max(z-base)>2*typical['relief_1km_mw_m']+1e-5:
            bad=[*bad,'constructor_raise_limit']
        if not bad:break
    else:
        if not repair_shape:
            return dict(hold=True,unqualified=bad,measures=metrics),None
        from residual import forms
        for z,fit in forms(original,fixed,base,wet,dy,dx,2*typical['relief_1km_mw_m']):
            metrics,bad=measured(z,wet,f,ranges)
            if not bad:
                share=fit['share']
                break
        else:
            return dict(hold=True,unqualified=bad,measures=metrics),None
    assert np.array_equal(z[fixed],base[fixed]) and np.all(z[wet]==0)
    rec,route=check_routes(z,~wet,wet,dy,dx)
    assert route['all_reach_sea'] and route['raw_sinks']==0 and route['dry_edges_crossing_divide']==0
    return dict(frame=f,measures=metrics,panels=len(cuts)-1,seam_samples=int((len(cuts)-2)*base.shape[1-axis]),
        dry_samples=int((~wet).sum()),marine_stage_samples=int(wet.sum()),upper_height_share=share,knee_m=knee,shape_fit=fit,
        dry_area_km2=float((~wet*dx[:,None]).sum()*dy/1e6),raw_sea_outlets=route['fine_outlets']),dict(
        land_height_m=np.where(wet,np.nan,z),water_surface_m=np.where(wet,0.,np.nan),
        receiver=rec,latitude=lat,longitude=lon)

def batches(rows):
    """Limit retained local data per tracked owner."""
    chunks=[];chunk=[];n=0
    for tile in rows:
        count=math.prod(tile['shape'])
        if n+count>1800000 and chunk:
            chunks.append(chunk);chunk=[];n=0
        chunk.append(tile);n+=count
    if chunk:chunks.append(chunk)
    return chunks
