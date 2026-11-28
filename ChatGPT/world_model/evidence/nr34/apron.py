"""Curved registered wet shore and joined nearshore relief at an actual lake or sea mouth."""
import numpy as np
from scipy import ndimage


def ease(t):
    t=np.clip(t,0.,1.);return t*t*(3.-2.*t)


class Shore:
    def __init__(self,mask,face,origin,scale,stage,marine):
        self.origin=origin;self.scale=scale;self.face=face;self.stage=stage;self.marine=marine
        signed=ndimage.distance_transform_edt(mask,sampling=scale)-ndimage.distance_transform_edt(~mask,sampling=scale)
        fair=ndimage.gaussian_filter(signed,(.78,1.02))
        # The native source owns all pixel centres. Reconstruct its boundary
        # between centres and enforce the fixed crossed face at the donor/receiver.
        fair=np.where(mask,np.maximum(65.,fair),np.minimum(-65.,fair))
        self.spline=ndimage.spline_filter(fair,order=3,mode='nearest')
        self.offset=float(ndimage.map_coordinates(self.spline,(face-origin)[:,None],order=3,prefilter=False)[0])

    def signed(self,xy):
        delta=(xy-self.face)*self.scale;d=np.hypot(*delta.T)
        signed=ndimage.map_coordinates(self.spline,(xy-self.origin).T,order=3,prefilter=False,mode='nearest')
        signed-=self.offset*np.exp(-.5*np.square(d/4100.))
        return d,signed

    def join(self,xy,dist,shore,ground,z,w,bank,regtie,width_ratio):
        region=dist<12800.
        opened=region&(shore>=0.)
        depth=np.maximum(shore,0.)
        east=xy[:,1]*self.scale[1];north=xy[:,0]*self.scale[0]
        shoal=.85+.14*np.sin(north/1700.+np.sin(east/4300.))+.06*np.sin((east+.47*north)/830.)
        far=(17. if self.marine else 8.5)
        shelf_depth=.08+far*(-np.expm1(-depth/(5200. if self.marine else 3500.)))*shoal
        # The interpolated estuary thalweg dominates its core; away from the
        # channel the local surveyed shoreline context gives a continuous shoal.
        old=np.isfinite(w)&opened
        existing=np.where(old,np.maximum(self.stage-z,0.),0.)
        weight=ease(np.maximum(0.,width_ratio-.18)/.76)
        blend=weight*shelf_depth
        smooth=.62
        combined=np.maximum(existing,blend)+smooth*np.log1p(np.exp(-np.abs(existing-blend)/smooth))
        combined=np.where(width_ratio<.19,existing,combined)
        depth=np.where(old,combined,shelf_depth)
        z[opened]=self.stage-np.maximum(.018,depth[opened])
        w[opened]=self.stage;bank[opened]=False;regtie[opened]=False
        on_dry=region&(shore<0.)&~np.isfinite(w)&np.isfinite(ground)
        # At the mouth the bank blends into a shore-facing strip anchored to the
        # same regional ground. Far from the mouth the original bank prevails.
        coastal=self.stage+np.maximum(.25,ground-self.stage)*ease((-shore)/2300.)
        merge=np.isfinite(z)&on_dry
        weight=ease((width_ratio-1.0)/1.65)
        z[merge]=(1.-weight[merge])*z[merge]+weight[merge]*coastal[merge]
        bare=~np.isfinite(z)&on_dry;z[bare]=coastal[bare];bank[on_dry]=True
        regtie[on_dry]=np.abs(z[on_dry]-ground[on_dry])<1.e-12
        return opened
