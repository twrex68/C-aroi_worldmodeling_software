"""Fit the marked southern course to its real lake and sea contacts and native regional bed."""
import os
from pathlib import Path
import numpy as np
from scipy import ndimage
from cearoi_native_geom_v1 import NativeTransform
from cearoi_metric_v1 import gc_km
from world_model.evidence.wa33.common import dispatch,write
from world_model.evidence.nr34.charts import texture,sstep
from world_model.lp_river_meanders import TRANSFORM
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity
from survey import HERE

def chain(points,tr):
    lat,lon=tr.latlon(*points.T)
    return np.r_[0.,np.cumsum(1000.*gc_km(lat[:-1],lon[:-1],lat[1:],lon[1:]))]

def sample(p,rate,tr):
    s=chain(p,tr);keep=np.r_[True,np.diff(s)>.00001];s=s[keep];p=p[keep]
    marks=np.r_[np.arange(0.,s[-1],rate),s[-1]]
    return marks,np.stack([np.interp(marks,s,q) for q in p.T],axis=1)

def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    tr=NativeTransform.from_json(root/TRANSFORM)
    with np.load(HERE/'survey_r3/out/SOUTH.npz') as f:
        box=f['bbox'];p=f['route'];src=f['raw_yx'];lake=f['lake'];sea=f['ocean'];cls=f['cls'];lid=f['lake_ids'];oldport=f['lake_exit'];newport=f['sea_approach']
    with np.load(HERE/'datum_r1/out/REGION.npz') as f:
        z=f['regional'];head=float(f['head']);assert np.array_equal(box,f['bbox'])
    declared.require_inside('lp',box.tolist(),root=root)
    faces=np.stack([.5*(p[0]+p[1]),.5*(p[-1]+p[-2])]);assert np.abs(p[1]-p[0]).sum()==1 and np.abs(p[-1]-p[-2]).sum()==1
    native=np.vstack([faces[0],p[1:-1],faces[1]])
    s,poly=sample(native,45.,tr);mean_lat=float(tr.latlon(*p.mean(0))[0]);scale=1000*np.asarray(tr.step_km(mean_lat))
    # Smooth raster sampling of the author-drawn axis into a continuous backbone.
    sm=ndimage.gaussian_filter1d(poly,37.,axis=0,mode='nearest')
    tangent=np.gradient(sm*scale,axis=0);normal=np.column_stack((tangent[:,1],-tangent[:,0]))/np.linalg.norm(tangent,axis=1)[:,None]
    ripple=750.*np.tanh(texture(len(s),162.,548))+245.*np.tanh(texture(len(s),61.,756))+58.*np.tanh(texture(len(s),32.,892))
    inland=(cls>=3)&(lid==0)
    clearance=ndimage.distance_transform_edt(inland,sampling=scale)
    space=ndimage.map_coordinates(clearance,(poly-box[:2]).T,order=1)
    freedom=sstep((space-230.)/1900.)*sstep(np.minimum(s,s[-1]-s)/4800.)
    river=poly+freedom[:,None]*(sm-poly+normal*ripple[:,None]/scale)
    # Ensure smoothing actually follows the originally traced line and stays on the land corridor.
    assert np.array_equal(river[[0,-1]],faces)
    ix=np.floor(river[1:-1]-box[:2]+.5).astype(int)
    assert not (lake|sea)[tuple(ix.T)].any()
    # Resample by physical arc length after the organic fine meanders are in place.
    _,river=sample(river,45.,tr);ds=chain(river,tr);L=ds[-1]
    regional=ndimage.map_coordinates(z,(river-box[:2]).T,order=1,mode='nearest')
    # Concave longitudinal grade, using a small downstream minimum fall. Stage derives
    # from the measured plain ring and the literal marine datum. It drops faster inland.
    v=ds/L
    water=head*(1.-v)*(.70+.30*(1.-v))
    assert (np.diff(water)<0).all() and water[0]==head and water[-1]==0
    # The regional plain-channel rule is a minimum 30 m incision. A smooth 50 m
    # centreline maintains strictly descending bed through local alluvial saddles.
    floor=np.minimum(water-(6.5+2.5*sstep(v)),ndimage.gaussian_filter1d(regional,72.)-30.)
    fall=.00004*ds
    bed=np.minimum.accumulate(floor+fall)-fall
    # Extend only into the *connected* signed lake/outlet cells, preserving any intervening island.
    def wet_curve(waypoints,mask):
        marks,rough=sample(waypoints,45.,tr)
        smooth=ndimage.gaussian_filter1d(rough,39.,axis=0,mode='nearest')
        half=ndimage.distance_transform_edt(mask,sampling=scale)
        clearance=ndimage.map_coordinates(half,(rough-box[:2]).T,order=1)
        delta=smooth-rough
        delta-=np.exp(-marks[:,None]/700.)*delta[0]+np.exp(-(marks[-1]-marks)[:,None]/700.)*delta[-1]
        allowance=np.maximum(0.,clearance-350.)
        length=np.linalg.norm(delta*scale,axis=1)
        now=rough+delta*np.minimum(1.,allowance/np.maximum(1.e-9,length))[:,None]
        now[[0,-1]]=rough[[0,-1]]
        for _ in range(14):
            missing=~mask[tuple(np.floor(now[1:-1]-box[:2]+.5).astype(int).T)]
            if not missing.any():break
            a=np.flatnonzero(missing)+1
            now[a]=(now[a]+rough[a])*.5
        else:raise ValueError('Unable to round lake or sea curve within its source footprint')
        return sample(now,45.,tr)
    ls,left=wet_curve(np.vstack((oldport,faces[0])),lake);rs,right=wet_curve(np.vstack((faces[1],newport)),sea)
    for pp,mask in [(left[:-1],lake),(right[1:],sea)]:
        assert mask[tuple(np.floor(pp-box[:2]+.5).astype(int).T)].all()
    yx=np.vstack((left[:-1],river,right[1:]))
    t=np.r_[ls[:-1]-ls[-1],ds,ds[-1]+rs[1:]]
    level=np.r_[np.full(len(left)-1,head),water,np.zeros(len(right)-1)]
    bottom=np.r_[np.full(len(left)-1,bed[0]),bed,bed[-1]-.00012*rs[1:]]
    wide=520.+105*np.tanh(texture(len(t),168.,333))+66*np.tanh(texture(len(t),62.,463))+95*sstep(t/L)
    assert np.all(np.diff(t)>0) and np.all(level>bottom) and np.all(np.diff(bottom)<=0)
    pack=args.out/'COURSE.npz';np.savez_compressed(pack,yx=yx,stage=level,thalweg=bottom,half_width_m=wide,
        station=t,scale=scale,shore_ids=[len(left)-1,len(left)+len(river)-2],faces=faces,original=src,affine=np.r_[tr.latlon(0,0),tr.latlon(1,1)])
    write(args.out/'FIT.json',dict(status='PASS',packet=file_identity(pack),head_m=head,river_length_km=L/1000,
        signed_faces=faces.tolist(),lake_approach_km=ls[-1]/1000,sea_approach_km=rs[-1]/1000,
        lake_stage_and_sea_m=[head,0],stage_fall_per_km=[float(np.min(-np.diff(water)/np.diff(ds))*1000),float(np.max(-np.diff(water)/np.diff(ds))*1000)],
        engineering_halfwidth_bounds_m=np.percentile(wide,[0,100]).tolist(),thalweg_depth_bounds_m=np.percentile(water-bed,[0,100]).tolist(),
        regional_minus_water_m=np.percentile(regional-water,[0,50,100]).tolist(),registry=declared.record()['registry_sha256']))

if __name__=='__main__':dispatch(main)
