"""Carve the two separate physical feeder valleys and route their river and banks into the receiving lake."""
import os
from pathlib import Path
import sys
import numpy as np
from scipy import ndimage
from world_model.evidence.nr34.channel import Curve,grade
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch,write
from world_model.safe_io import load_json,file_identity
from world_model.evidence.mr36.survey import HERE,EDGES,WHOLE
from cearoi_native_geom_v1 import NativeTransform
from world_model.lp_river_meanders import TRANSFORM
sys.path.append(str(HERE.parent/'hm33'))
from world_model.evidence.hm33.realism import gradnoise

def build(args,i,src,fit,donor):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',WHOLE,root=root)
    with np.load(src) as f:
        bbox=f['bbox'];cls=f['cls'];lid=f['lake_ids'];lake=f['lake'];sea=np.zeros_like(lake);object_area=f['rift']|(f['geology']!=0)
    with np.load(fit) as f:
        get=lambda name:f[name+str(i)]
        line=get('yx');s=get('station');water=get('stage');bed=get('thalweg');width=get('half_width_m');scale=get('scale');shore=int(get('shore_id'))
    with np.load(donor) as f:plain=f['ground'];fixed_lake=float(f['receiving_stage'])
    declared.require_inside('lp',bbox.tolist(),root=root)
    assert fixed_lake==water[-1]
    tr=NativeTransform.from_json(root/TRANSFORM);lat,lon=tr.latlon(0,0);lat1,lon1=tr.latlon(1,1);trans=[lat,lon,lat1-lat,lon1-lon]
    good=(cls>=3)&(lid==0)&~object_area;usable=good|lake
    SY=45;maxpitch=10512070.*np.deg2rad(trans[3])*np.cos(np.deg2rad(lat+(bbox[2]+.5)*trans[2]))
    SX=int(2*np.ceil((maxpitch/50.-1.)/2)+1)
    lo=bbox[:2];k=np.floor(line-lo+.5).astype(int)
    spine=np.zeros_like(sea);spine[tuple(k.T)]=True
    tube=ndimage.distance_transform_edt(~spine,sampling=scale)<=7750.
    from world_model.evidence.nr34.apron import Shore
    apertures=[Shore(lake,line[shore],lo,scale,fixed_lake,False)]
    ny,nx=np.indices(cls.shape)
    for sh in apertures:
        tube |= np.hypot((ny+lo[0]-sh.face[0])*scale[0],(nx+lo[1]-sh.face[1])*scale[1])<14700.
    rc=np.argwhere(tube&usable)
    assert not object_area[tuple(rc[good[tuple(rc.T)]].T)].any()
    curve=Curve(line,s,water,bed,width,scale)
    iy=(np.arange(SY)-SY//2)/SY;ix=(np.arange(SX)-SX//2)/SX
    iy,ix=np.broadcast_arrays(iy[:,None],ix[None,:])
    known=np.isfinite(plain)
    src=ndimage.distance_transform_edt(~known,return_distances=False,return_indices=True)
    regional=plain[tuple(src)]
    z=np.full((len(rc),SY,SX),np.nan);w=np.full_like(z,np.nan);regtie=np.zeros(z.shape,bool)
    touch=np.zeros(z.shape,bool);land=good[tuple(rc.T)];oc=sea[tuple(rc.T)];lk=lake[tuple(rc.T)]
    saltfine=np.zeros(z.shape,bool);lakefine=np.zeros(z.shape,bool)
    for first in range(0,len(rc),24):
        sl=slice(first,first+24);p=rc[sl]
        yp=p[:,0,None,None]+iy;xp=p[:,1,None,None]+ix
        ground=ndimage.map_coordinates(regional,np.stack((yp,xp)),order=1,mode='nearest')
        points=np.stack((yp+lo[0],xp+lo[1]),axis=-1).reshape(-1,2)
        factor=lambda a:np.broadcast_to(a[sl,None,None],yp.shape).ravel()
        lake_s=factor(lk).copy();sea_s=factor(oc).copy();near=[]
        for sh,field in zip(apertures,(lake_s,sea_s)):
            local=sh.signed(points);near.append(local)
            field[local[0]<12800.]=local[1][local[0]<12800.]>=0.
        dry_s=~(lake_s|sea_s)
        h,stage,bank,wet,along,extent,v=curve.fields(points,ground.ravel(),dry_s|lake_s,np.zeros_like(lake_s),np.zeros_like(lake_s))
        inlake=lake_s & np.isfinite(stage);h[inlake]+=fixed_lake-stage[inlake];stage[inlake]=fixed_lake
        tie=(v>=.982)&bank
        j,t,side=curve.project(points)
        half=width[j]+t*(width[j+1]-width[j])
        for sh,(distance,signed) in zip(apertures,near):
            if (distance<12800.).any():
                sh.join(points,distance,signed,ground.ravel(),h,stage,bank,tie,np.abs(side)/half)
        # Channel-side deposition and dissection follow the actual curved valley. Native
        # terrain outside the bank envelope and every existing regional tie stay exact.
        selected=bank&~tie&~np.isfinite(stage)
        if selected.any():
            ix0=np.where(selected)[0];pts=points[ix0];n,e=((pts-line[len(line)//2])*scale*.001).T
            warped_n=n+.71*gradnoise(n,e,4.7,.6,257)
            warped_e=e+.82*gradnoise(n,e,6.1,-.8,783)
            bar=gradnoise(warped_n,warped_e,1.27,.62,354,1.4)
            terrace=gradnoise(warped_n,warped_e,.54,-.73,631,1.8)
            fine=gradnoise(warped_n+.23*bar,warped_e,.19,.47,953,1.3)
            scar=np.exp(-((gradnoise(warped_n,warped_e,1.11,-.36,895)+.2*terrace)/.085)**2)
            grain=bar+.59*terrace+.31*fine-.21*scar
            low=water[j[ix0]]+t[ix0]*(water[j[ix0]+1]-water[j[ix0]])
            normalized=np.clip(v[ix0],0.,1.)
            taper=np.sin(np.pi*normalized)**.85
            cap=np.minimum(17.,1.8+.15*np.maximum(0.,ground.ravel()[ix0]-low))
            for sh,(ds0,signed0) in zip(apertures,near):
                shoreband=np.clip((-signed0[ix0]-65.)/1150.,0,1)*np.clip((6350.+signed0[ix0])/2400.,0.,1.)
                taper=np.maximum(taper,shoreband*np.clip((10900.-ds0[ix0])/3400.,0,1))
            h[ix0]=np.maximum(low+.14,h[ix0]+cap*taper*grain)
        inkbin=np.broadcast_to((cls[tuple(p.T)]==3)[:,None,None],yp.shape).ravel()
        held=inkbin&~np.isfinite(stage);h[held]=np.nan;bank[held]=False;tie[held]=False
        saltfine[sl]=sea_s.reshape(yp.shape);lakefine[sl]=lake_s.reshape(yp.shape)
        z[sl]=h.reshape(yp.shape);w[sl]=stage.reshape(yp.shape)
        regtie[sl]=tie.reshape(yp.shape)
        touch[sl]=((v<.030)&bank).reshape(yp.shape)
    retain=np.isfinite(z).any(axis=(1,2))
    z=z[retain];w=w[retain];regtie=regtie[retain];touch=touch[retain]
    rc=rc[retain];oc=oc[retain];lk=lk[retain];land=land[retain]
    saltfine=saltfine[retain];lakefine=lakefine[retain]
    coords=rc+lo
    keys={tuple(p):i for i,p in enumerate(rc)}
    adj=np.array([[[keys.get((a+i,b+j),-1) for j in (-1,0,1)] for i in (-1,0,1)] for a,b in rc],np.int32)
    wet=np.isfinite(w);channel=wet&~lakefine;lakewet=wet&lakefine
    raised=grade(w,lakewet,adj,1.e-8)
    isolated=channel&~np.isfinite(raised)
    isolated_n=int(isolated.sum())
    if isolated.any():
        kk,iy,ix=np.where(isolated);pt=coords[kk]+np.column_stack(((iy-SY//2)/SY,(ix-SX//2)/SX))
        edge,t,dy=curve.project(pt)
        assert np.all(abs(dy)>.72*(width[edge]*(1-t)+width[edge+1]*t)) and isolated_n<32
        z[isolated]=np.nan;w[isolated]=np.nan;wet&=~isolated;channel&=~isolated
    lifts=raised[channel]-w[channel]
    assert np.max(lifts)<.22,(EDGES[i],np.max(lifts))
    w[channel]=raised[channel];z[channel]+=lifts
    original_dry=np.isfinite(z)&~wet
    drygrade=grade(np.where(wet,w,z),wet,adj,1.e-7)
    unmodified_tie_heights=z[regtie].copy()
    before_dry_residual=drygrade[original_dry]-z[original_dry]
    original_max=float(np.max(before_dry_residual))
    erosion=dict(passes=[],maximum_remaining_fill_m=original_max,remaining_over_3m=int((before_dry_residual>3.).sum()))
    if original_max>3.:
        from world_model.evidence.mr36.bank_spill import open_saddles
        drygrade,erosion=open_saddles(z,w,adj,coords,regtie,drygrade,scale)
    orphan=original_dry&~np.isfinite(drygrade);z[orphan]=np.nan
    same_material=np.zeros_like(regtie);same_material[regtie]=(z[regtie]==unmodified_tie_heights)
    dry=original_dry&~orphan;preserved=regtie&same_material&dry&(drygrade==z);relief=drygrade[dry]-z[dry];z[dry]=drygrade[dry]
    assert (w[wet]>z[wet]).all() and (w[lakewet]==fixed_lake).all() and preserved.any()
    assert not dry[cls[tuple(rc.T)]==3].any()
    pp=dict(coords=coords,ground_or_bed_m=z,stage_m=w,subdivisions=np.array([SY,SX]),transform=trans,bank_regional_tie=preserved,bank_toe=touch&dry,lake_wet=lakewet,
            open_river=channel)
    out=args.out/('TERRAIN-'+str(i)+'.npz');np.savez_compressed(out,**pp)
    return dict(edge=EDGES[i],file=file_identity(out),actual_native_bins=len(coords),new_wet=int(wet.sum()),new_dry=int(dry.sum()),
        lake=int(lakewet.sum()),river=int(channel.sum()),exact_source_water_m=float(water[0]),fixed_lake_m=fixed_lake,
        fine_water_rise_max_m=float(lifts.max()),omitted_wet_fringe=isolated_n,unresolved_dry=int(orphan.sum()),
        ground_repair_percentiles_m=np.percentile(relief,[0,50,90,99,100]).tolist(),original_max_fill_m=original_max,
        saddle_erosion=erosion,regional_ties=int(preserved.sum()),subdivisions=[SY,SX])

def main(args):
    dat=HERE/'datum_r3/out/BASINS.npz';fit=HERE/'reach_r3/out/COURSES.npz';src=HERE/'survey_r1/out/FEEDERS.npz'
    assert file_identity(dat)==load_json(dat.parent/'HEIGHTS.json')['packet'] and file_identity(fit)==load_json(fit.parent/'GRADES.json')['packet']
    # Each feeder is separately restartable and retains its own geographical and absolute head controls.
    rows=[build(args,i,src,fit,dat) for i in (0,1)]
    write(args.out/'BUILD.json',dict(status='PASS',edges=rows,dat=file_identity(dat),fit=file_identity(fit),registry=declared.record()['registry_sha256']))
if __name__=='__main__':dispatch(main)
