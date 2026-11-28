"""Build the complete southern lake-outlet terrain and water from its rebuilt ring to the drawn coast."""
import os
from pathlib import Path
import numpy as np
from scipy import ndimage
from world_model.evidence.nr34.channel import Curve,grade
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch,write
from world_model.safe_io import load_json,file_identity

HERE=Path(__file__).resolve().parent
SY=45
import sys
sys.path.append(str(HERE.parent/'hm33'))
from world_model.evidence.hm33.realism import gradnoise


def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    controls=HERE/'survey_r3/out/SOUTH.npz';fitted=sorted(HERE.glob('reach_r*/out/COURSE.npz'))[-1]
    assert file_identity(fitted)==load_json(fitted.parent/'FIT.json')['packet']
    with np.load(fitted) as f:
        line=f['yx'];s=f['station'];water=f['stage'];bed=f['thalweg'];width=f['half_width_m'];scale=f['scale'];shore=f['shore_ids']
        lat,lon,lat1,lon1=f['affine'];trans=[lat,lon,lat1-lat,lon1-lon]
    with np.load(controls) as f:
        bbox=f['bbox'];cls=f['cls'];sea=f['ocean'];lake=f['lake'];object_area=f['rift']|(f['geology']!=0);lid=f['lake_ids']
    datum=HERE/'datum_r1/out/REGION.npz'
    assert file_identity(datum)==load_json(datum.parent/'DATUM.json')['packed']
    with np.load(datum) as f:plain=f['regional'];assert np.array_equal(bbox,f['bbox'])
    declared.require_inside('lp',bbox.tolist(),root=root)
    old=np.zeros_like(sea)
    good=np.isin(cls,[3,12])&(lid==0)&~object_area;usable=good|sea|lake
    # An old 2 km-wide mapped river bin can contain the marked main course as well as
    # independently inked water. Only publish its demonstrated new wet bed here.
    maxpitch=10512070.*np.deg2rad(trans[3])*np.cos(np.deg2rad(lat+(bbox[2]+.5)*trans[2]))
    SX=int(2*np.ceil((maxpitch/50.-1.)/2)+1)
    lo=bbox[:2];k=np.floor(line-lo+.5).astype(int)
    spine=np.zeros_like(sea);spine[tuple(k.T)]=True
    tube=ndimage.distance_transform_edt(~spine,sampling=scale)<=7750.
    from world_model.evidence.nr34.apron import Shore
    apertures=[Shore(lake,line[shore[0]],lo,scale,water[0],False),Shore(sea,line[shore[1]],lo,scale,0.,True)]
    ny,nx=np.indices(cls.shape)
    for sh in apertures:
        tube |= np.hypot((ny+lo[0]-sh.face[0])*scale[0],(nx+lo[1]-sh.face[1])*scale[1])<14700.
    rc=np.argwhere(tube&usable)
    assert not old[tuple(rc.T)].any() and not object_area[tuple(rc[good[tuple(rc.T)]].T)].any()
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
        h,stage,bank,wet,along,extent,v=curve.fields(points,ground.ravel(),dry_s,lake_s,sea_s)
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
    wet=np.isfinite(w);fresh_wet=wet&~saltfine&~lakefine
    marine=wet&saltfine;lakewet=wet&lakefine
    initial=np.where(wet&~lakewet,w,np.nan)
    raised=grade(initial,marine,adj,1.e-8)
    isolated=fresh_wet&~np.isfinite(raised)
    packet_omissions=[]
    if isolated.any():
        kk,ii,jj=np.where(isolated)
        samples=coords[kk]+np.stack(((ii-SY//2)/SY,(jj-SX//2)/SX),axis=1)
        seg,frac,lateral=curve.project(samples)
        spans=width[seg]*(1-frac)+width[seg+1]*frac
        assert np.all(abs(lateral)>spans*.73),(samples.tolist(),lateral.tolist(),spans.tolist())
        assert len(samples)<=30 and not any( ((np.floor(samples+.5).astype(int)==p0).all(axis=1)).any() for p0 in (line[0],line[-1]) )
        packet_omissions=[dict(native_yx=pt.tolist(),axis_distance_m=float(abs(d0)),axis_halfwidth_m=float(w0)) for pt,d0,w0 in zip(samples,lateral,spans)]
        # Omit isolated footprint fringes from the issued chart. No permanent source-water bin becomes dry.
        z[isolated]=np.nan;w[isolated]=np.nan
        wet=wet&~isolated;fresh_wet=fresh_wet&~isolated
    stage_lift=raised[fresh_wet]-w[fresh_wet]
    assert stage_lift.max()<.03,stage_lift.max()
    w[fresh_wet]=raised[fresh_wet];z[fresh_wet]+=stage_lift
    # Condition only the dry banks, holding every water surface exactly; dry areas
    # detached from the measured water by another owner remain unissued.
    dry=np.isfinite(z)&~wet
    watergrade=grade(np.where(wet,w,z),wet,adj,1.e-7)
    unsupported=dry&~np.isfinite(watergrade);drop=int(unsupported.sum())
    z[unsupported]=np.nan;dry&=~unsupported
    adjustments=watergrade[dry]-z[dry]
    original_ties=regtie&dry
    preserved=original_ties&(z==watergrade)
    z[dry]=watergrade[dry]
    assert (z[wet]<w[wet]).all() and np.isfinite(w[lakewet]).all()
    assert np.all(w[lakewet]==water[0]) and np.all(w[marine]==0.)
    dry_tie=int(preserved.sum());assert dry_tie>0 and (touch&dry).any()
    packet=args.out/'TERRAIN.npz'
    np.savez_compressed(packet,coords=coords,ground_or_bed_m=z,stage_m=w,sea_native=oc,lake_native=lk,
          subdivisions=[SY,SX],transform=trans,bank_regional_tie=preserved,bank_toe=touch&dry,sea_wet=marine,lake_wet=lakewet)
    q=lambda v:np.percentile(v,[0,50,90,99,100]).tolist()
    write(args.out/'BUILD.json',dict(status='PASS',file=file_identity(packet),model=file_identity(HERE.parent/'nr34/channel.py'),
          shoreline_model=file_identity(HERE.parent/'nr34/apron.py'),revision=2,
          sources=[file_identity(controls),file_identity(fitted)],native_blocks=len(coords),dry_bank_fine=int(dry.sum()),
          open_channel_fine=int(fresh_wet.sum()),all_wet=int(wet.sum()),lake_witness_area_fine=int(lakewet.sum()),
          marine_area_fine=int(marine.sum()),exact_regional_bank_fine=dry_tie,outer_support_before_condition=int(original_ties.sum()),
          toe_bank_fine=int((touch&dry).sum()),retained_water_and_bank_fine=int(np.isfinite(z).sum()),
          disconnected_dry_omitted=drop,maximum_water_grade_adjustment_m=float(stage_lift.max()),
          bank_drainage_lifts_m=q(adjustments),depth_m=q((w-z)[wet]),
          exact_lake_stage=water[0],exact_ocean_stage=0.,isolated_fringe_omissions=packet_omissions,original_mapped_river_wet_cells=int(np.sum(wet[cls[tuple(rc.T)]==3])),physical_identity='ink-10-e01 Southern great-lake outlet',
          registry=declared.record()['registry_sha256']))


if __name__=='__main__':dispatch(main)
