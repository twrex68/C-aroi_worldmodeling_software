"""Construct the signed 35/65 hills and their traced approach to actual marine water at full LP spacing."""
import os
from pathlib import Path
import numpy as np
from scipy import ndimage
from cearoi_native_geom_v1 import NativeTransform
from world_model.lp_river_meanders import TRANSFORM,TRANSFORM_SHA
from world_model.lp_terrain_bindings import checked_sha
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from world_model.evidence.wa33.common import dispatch,write
from hills import graded,incise,drainage,hill_relief,lattice_noise

HERE=Path(__file__).resolve().parent


def main(args):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    site=HERE/'survey_r1/out/35-65.npz';join=HERE/'contacts_r1/out/35-65-route.npz'
    s=next(r for r in load_json(HERE/'survey_r1/out/SITES.json')['rows'] if r['block']=='35/65')
    j=next(r for r in load_json(HERE/'contacts_r1/out/ROUTES.json')['sites'] if r['block']=='35/65')
    assert file_identity(site)==s['sources'] and file_identity(join)==j['route']
    with np.load(site) as f:
        B=f['bbox'];base=f['base'];cls=f['classes'];labels=f['stamp_id'];summit=f['source_summit_m'];rough_region=f['rough']
        spacing=f['step_km'];coast=f['coast_km'];geo=f['land']
    declared.require_inside('lp',list(map(int,B)),root=root)
    with np.load(join) as f:
        dry=f['dry'];patch=f['authored'];marine=f['marine'];blocked=f['reserved']|f['previous']
    assert not np.any((cls[dry]!=12)|blocked[dry]) and not np.any(rough_region[patch])
    assert (dry&patch).sum()==4744 and np.any(dry&~patch)
    tr=NativeTransform.from_json(root/TRANSFORM);checked_sha(root/TRANSFORM,TRANSFORM_SHA)
    use=dry|marine;rc=np.argwhere(use);positions=rc+B[:2]
    pm=marine[tuple(rc.T)];ruled=patch[tuple(rc.T)]
    lookup={tuple(p):i for i,p in enumerate(rc)}
    contacts=np.array([[[lookup.get((p[0]+a,p[1]+b),-1) for b in (-1,0,1)] for a in (-1,0,1)] for p in rc],np.int32)
    step_y,step_x=tr.step_km(float(tr.latlon(positions[:,0].max()+.5,B[1])[0]))
    sy=int(np.ceil(step_y*1000/50));sx=int(np.ceil(step_x*1000/50))
    if sy%2==0:sy+=1
    if sx%2==0:sx+=1
    lat0,lon0=map(float,tr.latlon(0,0));lat1,lon1=map(float,tr.latlon(1,1))
    dy=(lat0-lat1)/sy;dx=(lon1-lon0)/sx;radius=10512070.
    ns=radius*np.deg2rad(dy);ew=radius*np.deg2rad(dx)*np.cos(np.deg2rad(lat0-positions[:,0]*sy*dy))
    assert max(ns,ew.max())<=50.
    # The patch borders part of the original mountain 208 ink. Adjacent native
    # hill slopes carry the local mean around this shoulder. Its summit stays
    # outside the parcel. No cell of the stamped mountain is overwritten.
    mountain=(labels==208)&(cls==5)
    assert mountain.any() and not (dry&mountain).any()
    coast_wave=ndimage.distance_transform_edt(~patch,sampling=spacing)
    mask_weight=np.exp(-(coast_wave/3.4)**2)
    # Lone relief is assigned inside stamped ink. The surrounding hill country
    # uses the independent regional plain mean and the R19 signed amplitude.
    anchor=float(np.median(summit[mountain]))
    local_base=base
    # Stream directions will come from actual downhill relief. The smooth macro
    # texture crosses the arbitrary block outline, then fades to the adjoining
    # plains where the documented collector continues to sea.
    shape=(len(rc),sy,sx);pot=np.zeros(shape);floor=np.zeros(shape);membership=np.zeros(shape,np.float32)
    mean=np.zeros(shape,np.float32)
    for first in range(0,len(rc),96):
        sl=slice(first,first+96);pp=rc[sl]
        ry=pp[:,0,None,None]+(np.arange(sy)[None,:,None]-sy//2)/sy
        rx=pp[:,1,None,None]+(np.arange(sx)[None,None,:]-sx//2)/sx
        y,x=np.broadcast_arrays(ry,rx)
        coord=np.stack((y,x))
        base50=ndimage.map_coordinates(local_base,coord,order=1,mode='nearest')
        weight=np.clip(ndimage.map_coordinates(mask_weight,coord,order=1,mode='nearest'),0.,1.)
        coast_distance=np.maximum(0.,ndimage.map_coordinates(coast,coord,order=1,mode='nearest'))
        elevation_mean=base50*np.minimum(1,coast_distance/1.8)
        ground_y=(y+B[0])*spacing[0];ground_x=(x+B[1])*spacing[1]
        from realism import rock
        variation=rock(ground_y,ground_x)
        amp=100.*weight
        pot[sl]=np.maximum(.01,elevation_mean+weight*variation+(1-weight)*3*lattice_noise(ground_y,ground_x,1.8,23))
        floor[sl]=np.maximum(.005,elevation_mean-amp-(1-weight)*4.)
        membership[sl]=weight;mean[sl]=elevation_mean
    from realism import coarse_field,raw_grade
    target,model=coarse_field(pot,floor,pm,contacts,positions,ns,ew)
    upper=mean+99.8*membership+3.8*(1-membership)
    target=np.minimum(target,upper)
    final=raw_grade(target,floor,pm,contacts,ns,ew)
    assert np.isfinite(final).all()
    from hollows import rounded
    former=(final-target)[ruled]
    model['initial_over_one_m']=int((former>1.).sum())
    for _ in range(2):
        target,final,physical=rounded(target,final,floor,pm,contacts,positions,ns,ew)
        model.setdefault('local_saddle_corrections',[]).append(physical)
        if ((final-target)[ruled]>1.).mean()<.018:break
    model['local_saddles_code']=file_identity(HERE/'hollows.py')
    adjustments=(final-target)[ruled]
    model.update(code=file_identity(HERE/'realism.py'),upward_conditioning_m=np.percentile(adjustments,[50,75,90,95,99,100]).tolist(),
                 conditioning_over_one_m=int((adjustments>1.).sum()),conditioning_over_three_m=int((adjustments>3.).sum()))
    receiver,runoff,_=drainage(final,pm,contacts,ns,ew,True)
    deep=float(np.maximum(0.,pot-final).max())
    assert (receiver[~pm]>0).all() and (final[pm]==0.).all()
    support=(ew[~pm]*ns*sy*sx).sum()
    assert abs(runoff[pm].sum()-support)<support*1.e-10
    residual=final[ruled]-mean[ruled]
    assert residual.min()>=-100.01 and residual.max()<=100.01,(residual.min(),residual.max())
    new=args.out/'HILLS.npz'
    # The absolute profile and receiver codes are the restartable production fields.
    np.savez_compressed(new,coords=positions,height_m=final,receiver_code=receiver,marine=pm,
                        ruled=ruled,subdivision=[sy,sx],latitude_at_y0=lat0,longitude_at_x0=lon0,dlat_deg=dy,dlon_deg=dx)
    area_r=ew*ns*sy*sx/1.e6
    basin_discharge=runoff[pm].sum(axis=(1,2))/1.e6
    oceans=np.argwhere(pm).ravel()
    write(args.out/'HILLS.json',dict(status='PASS',owned_block='35/65',signed_native=int(ruled.sum()),form='D-111 hill country',
          irregular_mesh=model,
          dry=int((~pm).sum()*sy*sx),ruled_dry=int(ruled.sum()*sy*sx),join_dry=int((~ruled&~pm).sum()*sy*sx),
          approximate_dry_area_km2=float(area_r[~pm].sum()),approximate_ruled_area_km2=float(area_r[ruled].sum()),
          native_marine=positions[oceans].tolist(),mfd_water_contributing_area_km2=basin_discharge.tolist(),
          dry_min_max_m=[float(final[~pm].min()),float(final[~pm].max())],relative_to_regional_mean_m=[float(residual.min()),float(residual.max())],
          mean_dry_adjustment_from_potential_m=float(np.mean(pot[~pm]-final[~pm])),greatest_runoff_incision_m=float(deep),
          largest_fine_mfd_accumulation_km2=float(runoff[~pm].max()/1.e6),summit_stamp_outside_parcel=208,registered_neighbour_summit_m=anchor,
          maximum_pitch_m=float(max(ns,ew.max())),subdivision=[sy,sx],coded_receivers=file_identity(HERE/'hills.py'),
          construction=file_identity(Path(__file__)),source_geography=file_identity(site),source_route=file_identity(join),
          packed=file_identity(new),registry=declared.record()['registry_sha256']))


if __name__=='__main__':
    dispatch(main)
