"""Resolve the approved central canyon surfaces on the native 50 m geographic grid."""
import os
from pathlib import Path

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

from form import MOVES, deposits, flood, routes
from world_model.evidence.wr35.survey import EV, HERE, WHOLE, BASE, controls
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json


def mix(values,i,f):
    if values.ndim==2:f=f[:,None]
    return values[i]*(1-f)+values[i+1]*f


def main(args):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',WHOLE,root=data)
    survey=load_json(HERE/'survey_r2/out/SURVEY.json')
    assert survey['status']=='PASS' and sum(survey['blocks'].values())==0
    course,model,prior=controls(data)
    chain=course.chainage_m*.001
    start,end=survey['amendment']['full_support_km']
    store=Path(load_json(POLICY)['destination'])
    j=load_json(store/'restart/inland/south/grid.json')
    assert j['stations']==34356 and j['planet_radius_m']==course.radius_m
    aff=np.array(j['affine_native_centers_to_lonlat'])
    assert aff[2]==aff[4]==0
    sr=course.radius_m
    radius=sr*1.e-3
    with np.load(HERE/'survey_r2/out/SUPPORT.npz') as f:
        bbox=f['bbox'];selected=f['selected'];dist=f['dist'];sta=f['sta']
        blocked=(f['bank_requires_feature_fit']|f['bank_requires_mean_fit']|f['bank_mean_held']|
                 f['bank_source_unclassified']|f['bank_source_protected']|f['valley_grade_applied']|
                 (f['island_id']>0)|((f['feature_id']!=0)&(f['feature_id']!=6)))
    declared.require_inside('lp',bbox.tolist(),root=data)
    native_y,native_x=np.where(selected&(dist<19.))
    top,left=bbox[:2]+[native_y.min()-2,native_x.min()-2]
    bot,right=bbox[:2]+[native_y.max()+3,native_x.max()+3]
    sy=int(np.ceil(np.deg2rad(-aff[5])*sr/50.))
    sx=int(np.ceil(np.deg2rad(aff[1])*sr*np.cos(np.deg2rad(aff[3]+bot*aff[5]))/50.))
    h,w=map(int,((bot-top)*sy,(right-left)*sx))
    ny=top-.5+(np.arange(h)+.5)/sy
    nx=left-.5+(np.arange(w)+.5)/sx
    lat=aff[3]+aff[5]*ny
    ns=np.deg2rad(-aff[5])*sr/sy
    ew=np.deg2rad(aff[1])*sr*np.cos(np.deg2rad(lat))/sx
    assert ns<=50.001 and ew.max()<=50.001
    # Source grid tests use the source's complete coarse neighbourhood; it only accelerates
    # the exact shoreline and side tests made on the fine samples themselves.
    screen=(dist<21.)&(sta>=start-5.)&(sta<=end+5.)
    screen=ndimage.maximum_filter(screen,size=3)
    others=[];ranges=[]
    for m in prior.bank_join.models[1:]:
        pos=m.data['native_yx']
        q=(pos[:,0]>top-15)&(pos[:,0]<bot+15)&(pos[:,1]>left-15)&(pos[:,1]<right+15)
        if not q.any():continue
        xyz=model.xyz(*pos.T)
        step=np.linalg.norm(np.diff(xyz,axis=0),axis=1)*radius
        margin=max(8.,float(step.max())/2.+6.+.5*max(m.data['width_km']))
        others.append(cKDTree(xyz[q]));ranges.append(margin)
    target=np.full((h,w),np.nan)
    water=np.full((h,w),np.nan)
    wetbed=np.full((h,w),np.nan)
    design=np.full((h,w),np.nan)
    core=np.zeros((h,w),bool)
    oldstage=course.old_stage_m;hi=course.stages['saral'];lo=course.stages['carrand']
    trial=source_owned=0
    yorigin=(ny[0]+ny[-1])*.5
    xorigin=(nx[0]+nx[-1])*.5
    xkm=np.deg2rad(aff[1])*radius*np.cos(np.deg2rad(aff[3]+aff[5]*yorigin))
    ykm=np.deg2rad(-aff[5])*radius
    for row in range(0,h,24):
        stop=min(row+24,h)
        ni=np.floor(ny[row:stop]+.5).astype(int)-bbox[0]
        nj=np.floor(nx+.5).astype(int)-bbox[1]
        yy,xx=np.where(screen[ni[:,None],nj[None,:]])
        yy+=row
        for s in range(0,len(yy),8192):
            iy=yy[s:s+8192];ix=xx[s:s+8192];y=ny[iy];x=nx[ix]
            pts=model.xyz(y,x)
            v=model.sample_xyz(pts)
            i=v['segment'];f=v['fraction']
            station=mix(chain,i,f)
            within=(station>=start)&(station<=end)
            if not within.any():continue
            width=v['width_km'];radius_at=v['distance_km'];q=radius_at-width*.5
            stage=hi+(lo-hi)*(oldstage[0]-v['centre_water_m'])/(oldstage[0]-oldstage[-1])
            wet=within&(v['kind']==1)
            py,px=iy[wet],ix[wet]
            water[py,px]=stage[wet]
            wetbed[py,px]=stage[wet]-(v['centre_water_m'][wet]-v['bed_m'][wet])
            target[py,px]=stage[wet]
            leftside=v['signed_distance_km']>=0
            ds=np.where(leftside[:,None],mix(model.banks['left_distance_from_shore_km'],i,f),
                                            mix(model.banks['right_distance_from_shore_km'],i,f))
            hs=np.where(leftside[:,None],mix(model.banks['left_height_above_water_m'],i,f),
                                            mix(model.banks['right_height_above_water_m'],i,f))
            dry=within&(v['kind']==2)&v['bank_changed']&(q>=0.)
            trial+=int(dry.sum())
            allowed=~blocked[np.floor(y+.5).astype(int)-bbox[0],np.floor(x+.5).astype(int)-bbox[1]]
            for tree,limit in zip(others,ranges):
                allowed &= tree.query(pts)[0]*radius>limit
            source_owned+=int((dry&~allowed).sum())
            dry&=allowed
            if not dry.any():continue
            py,px=iy[dry],ix[dry]
            base=stage[dry]+v['minimum_land_m'][dry]-v['centre_water_m'][dry]
            d0,terrace,rim,outer=ds[dry].T
            extra=deposits((y[dry]-yorigin)*ykm,(x[dry]-xorigin)*xkm,q[dry],terrace,rim,outer,hs[dry,2],hs[dry,1])
            target[py,px]=base+extra
            design[py,px]=base
            core[py,px]=q[dry]<=rim
    wet=np.isfinite(water);dry=np.isfinite(design)
    assert np.array_equal(np.isfinite(target),wet|dry) and wet.any() and dry.any()
    finished=flood(target,wet,ns,ew)
    dirs,keep=routes(finished,wet,ns,ew)
    dry_before=int(dry.sum());first=int((keep&dry).sum())
    # A finite cutoff along a divide may expose an illegal diagonal. Repeat the physical routing
    # on the actual retained raster, including both cardinal side cells of every diagonal.
    for _ in range(12):
        finished[~keep]=np.nan
        dirs,nextkeep=routes(finished,wet,ns,ew)
        if np.array_equal(nextkeep,keep):break
        keep=nextkeep
    else:raise ValueError('Retained canyon mask routing did not stabilize')
    finished[wet]=wetbed[wet]
    retained=keep&dry
    delta=finished[retained]-design[retained]
    spill=finished[retained]-target[retained]
    assert (delta>=0).all() and np.isfinite(finished).sum()==keep.sum()
    assert np.isfinite(wetbed[wet]).all() and (water[wet]>wetbed[wet]).all()
    # Preserve the complete approved river water. Incoming is counted from actual neighboring land.
    border=ndimage.binary_dilation(wet,structure=np.ones((3,3)))&retained
    geo=[aff[0]+aff[1]*(left-.5),aff[1]/sx,0.,aff[3]+aff[5]*(top-.5),0.,aff[5]/sy]
    packet=args.out/'CANYON.npz'
    np.savez_compressed(packet,elevation=finished,stage=water,receiver=dirs,native_bbox=[top,left,bot,right],
                        subdivision=[sy,sx],affine=geo,ns=ns,ew=ew)
    row_area=(sr*sr*np.deg2rad(geo[1])*(np.sin(np.deg2rad(lat-geo[5]/2))-np.sin(np.deg2rad(lat+geo[5]/2))))*1.e-6
    by={}
    for a in range(top//96,(bot-1)//96+1):
        for b in range(left//96,(right-1)//96+1):
            r0=max(0,(a*96-top)*sy);r1=min(h,((a+1)*96-top)*sy)
            c0=max(0,(b*96-left)*sx);c1=min(w,((b+1)*96-left)*sx)
            if r0>=r1 or c0>=c1:continue
            dr=retained[r0:r1,c0:c1].sum(axis=1);we=wet[r0:r1,c0:c1].sum(axis=1)
            if dr.sum()+we.sum():by[f'{a}/{b}']=dict(dry=int(dr.sum()),wet=int(we.sum()),
                  dry_km2=float(dr@row_area[r0:r1]),wet_km2=float(we@row_area[r0:r1]))
    report=dict(status='PASS',registry=declared.record()['registry_sha256'],support_km=[start,end],named_long_core_km=[785,920],
           native_bbox=[int(v) for v in (top,left,bot,right)],shape=[h,w],subdivision=[sy,sx],spacing_m=[float(ew.min()),float(ew.max()),float(ns)],
           blocks=by,eligible_pre_ownership=trial,protected_branch_or_land=source_owned,branch_protection_km=ranges,
           terrain_candidates=dry_before,water_draining_dry=int(retained.sum()),candidate_to_other_receivers=dry_before-int(retained.sum()),
           diagonal_mask_recheck_removed=first-int(retained.sum()),retained_river_cells=int(wet.sum()),
           supported_dry_near_water=int(border.sum()),retained_signed_inner_banks=int((retained&core).sum()),
           relief_above_signed_profile_p50_p90_p99_max_m=np.percentile(delta,[50,90,99,100]).tolist(),
           spill_rise_p50_p90_p99_max_m=np.percentile(spill,[50,90,99,100]).tolist(),
           terrain_limits_m=np.nanpercentile(finished[retained],[0,100]).tolist(),stage_limits_m=np.nanpercentile(water,[0,100]).tolist(),
           source_survey=file_identity(HERE/'survey_r2/out/SURVEY.json'),form=file_identity(HERE/'form.py'),packed=file_identity(packet))
    write(args.out/'BUILD.json',report)


if __name__=='__main__':dispatch(main)
