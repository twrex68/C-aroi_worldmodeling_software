"""Constrain cumulative displacement at corresponding authored stations."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from cearoi_metric_v1 import RADIUS_KM, gc_km

def constrain(original, proposed, limits, anchors=()):
    # Coordinates are in geographic latitude, longitude. Never compare against the previous iteration.
    a,b=(np.asarray(v,dtype=float) for v in (original,proposed))
    if a.shape!=b.shape or a.ndim!=2 or a.shape[1]!=2 or len(a)<2 or not np.isfinite([a,b]).all():
        raise ValueError('Need finite ordered station pairs')
    if np.any(np.abs(a[:,0])>=90):raise ValueError('Singular latitude')
    scale=RADIUS_KM*np.pi/180*np.column_stack((np.ones(len(a)),np.cos(np.radians(a[:,0]))))
    delta=b-a
    delta[:,1]=(delta[:,1]+180)%360-180
    cap=np.array([limits['north_south_km'],limits['east_west_km']])
    d=np.clip(delta*scale,-cap,cap)
    pin=np.zeros(len(a),bool)
    pin[[0,-1]]=True
    if len(anchors):pin[np.asarray(anchors,dtype=int)]=True
    d[pin]=0
    s=np.r_[0.,np.cumsum(gc_km(*a[:-1].T,*a[1:].T))]
    if np.any(np.diff(s)<=0):raise ValueError('Coincident authored stations')
    grid=np.linspace(0,s[-1],max(3,int(np.ceil(s[-1]))+1))
    def trend(offset):
        # 50 km smoothing is an engineering screen for continental drift.
        sigma=min(50.,s[-1]/4)/(grid[1]-grid[0])
        return np.column_stack([np.interp(s,grid,gaussian_filter1d(np.interp(grid,s,col),sigma,mode='nearest')) for col in offset.T])
    d=np.clip(d-trend(d),-cap,cap)
    d[pin]=0
    # Limit changes of direction at long baselines and prevent short reaches folding back.
    lat,lon=a.T
    east=(np.diff(lon)+180)%360-180
    step=np.column_stack((np.diff(lat),east))*(scale[:-1]+scale[1:])/2
    local=np.linalg.norm(np.diff(d,axis=0),axis=1)/np.linalg.norm(step,axis=1)
    # Dampen locally where proposed bank movement exceeds the station spacing.
    for _ in range(24):
        if local.max()<=.8:break
        factor=np.minimum(1.,.75/np.maximum(local,1.e-12))
        d*=np.minimum(np.r_[1,factor],np.r_[factor,1])[:,None]
        local=np.linalg.norm(np.diff(d,axis=0),axis=1)/np.linalg.norm(step,axis=1)
    d*=min(1.,.8/max(1.e-12,local.max()),.1/max(1.e-12,np.max(abs(trend(d))/cap)))
    moved=a+d/scale
    if np.any(abs((moved-a)*scale)>cap+1.e-8) or not np.array_equal(moved[pin],a[pin]):
        raise ValueError('Migration violated a control')
    return moved,dict(max_ns_km=float(abs(d[:,0]).max()),max_ew_km=float(abs(d[:,1]).max()),max_smoothed_fraction=float((abs(trend(d))/cap).max()))
