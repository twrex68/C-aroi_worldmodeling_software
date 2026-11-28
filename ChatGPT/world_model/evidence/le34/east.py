"""Geographic continuation of the legacy eastern marine frontages with its overlapping native source cells fixed."""
import numpy as np
from scipy.ndimage import map_coordinates,grey_erosion
import cearoi_metric_v1 as planet
from world_model.evidence.la33.alluvium import cut_connected,deposits,measures
from world_model.evidence.la33.relief import ShapeLimit

def construct(site,old,latitude):
    source=site['source']['frame'];w=site['width'];h=len(old)
    dy=source['dlat_deg']*planet.KM_PER_DEG*1000
    dx=source['dlon_deg']*planet.KM_PER_DEG*1000*np.cos(np.radians(latitude))
    assert max(dy,float(dx.max()))<50.000001
    f=dict(source,W=w,lon_w=source['lon_w']-w*source['dlon_deg'])
    lon=f['lon_w']+(np.arange(w)+.5)*f['dlon_deg']
    sy,ystep=site['fine_y'];sx,xstep=site['fine_x']
    a,b,c,d=site['owner']
    yx=np.broadcast_arrays((sy+np.arange(h)*ystep-a+1.)[:,None],(sx-np.arange(w)[::-1]*xstep-b+1.)[None,:])
    distance=map_coordinates(np.asarray(site['coast_km'],float),yx,order=1,mode='nearest',prefilter=False)
    travel=dx[:,None]*(1.+np.arange(w)[::-1])[None,:]/1000.
    local=old[:,:1]+.060*travel
    regional=np.maximum(local,planet.plains_height_m(distance)*np.minimum(distance/90.,1.))
    base=local+-np.expm1(-(travel/100.)**2)*(regional-local)
    assert np.all(np.diff(base,axis=1)<0)
    field=deposits(latitude,lon)
    cross=np.arange(w)[::-1][None,:]
    amp=-np.expm1(-(cross/(4.+np.exp(.6*field)))**2)
    anchors=np.broadcast_to(cross==0,base.shape).copy();side=np.zeros_like(anchors);side[[0,-1]]=True
    a0,b0=np.mgrid[-6:7,-6:7];bank=-(.095*np.hypot(a0,b0)+.017*(a0*a0+b0*b0))
    shoulder=np.minimum(np.minimum(np.arange(h),np.arange(h)[::-1])/4.,1.)[:,None]
    for scale in (1.,.86,1.16,.72,1.28):
        original=base+amp*(1.42+scale*field);trial=cut_connected(original,anchors,side)
        deepest=np.where(original-trial>.035,trial,1.e6)
        target=np.minimum(original,grey_erosion(deepest,structure=bank,mode='nearest'))
        candidate=original+shoulder*(target-original);candidate[anchors]=base[anchors]
        z=cut_connected(candidate,anchors,side)
        windows,bad=measures(z,f,1)
        if not bad:return z,f,dx,dy,windows,scale
    raise ShapeLimit(str(dict(failed=bad,windows=windows)))
