"""Map the local cross-shelf margin and glacial trough on the LP northern projection."""
import numpy as np
from scipy.ndimage import gaussian_filter1d, map_coordinates
from scipy.spatial import cKDTree

R = 10512070.
N = np.sin(np.radians(70.))
T = np.tan(np.pi/4+np.radians(70.)/2)
K = R*np.cos(np.radians(70.))*T**N/N
RHO = K/T**N

def project(lat,lon):
    rho=K/np.tan(np.pi/4+np.radians(lat)/2)**N
    theta=N*np.radians(lon-68)
    return np.stack((rho*np.sin(theta),RHO-rho*np.cos(theta)),axis=-1)

def inverse(x,y):
    rho=np.hypot(x,RHO-y)
    return np.degrees(2*np.arctan((K/rho)**(1/N))-np.pi/2),68+np.degrees(np.arctan2(x,RHO-y))/N

def geodesic(lat,lon):
    la,lo=np.radians(lat),np.radians(lon)
    half=np.sin(np.diff(la)/2)**2+np.cos(la[:-1])*np.cos(la[1:])*np.sin(np.diff(lo)/2)**2
    return np.r_[0.,np.cumsum(2*R*np.arcsin(np.sqrt(half)))]

def ease(t):
    t=np.clip(t,0.,1.)
    return t*t*(3-2*t)

class Shelf:
    def __init__(self,tf,meta,old,zroute,zregion):
        self.meta=meta
        self.face=np.array(meta['face_native_yx'])
        self.mat=np.array(meta['native_to_along_across_m'])
        self.geo=np.array(tf.latlon(*self.face))
        self.ll=np.array([np.array(tf.latlon(*(self.face+q)))-self.geo for q in np.eye(2)])
        self.old=old
        self.c=np.median(old['across_m'][old['axis'][:,-1]])
        self.end=old['along_m'][-1]
        axis=np.array([np.median(old['across_m'][old['axis'][:,j]]) for j in range(len(old['along_m'])-17,len(old['along_m']))])
        slope=np.polyfit(old['along_m'][-17:]-self.end,axis-self.c,1)[0]
        t=np.array([1.,slope])/np.hypot(1.,slope);d=np.array([-t[1],t[0]])
        self.basis=np.stack((t,d))
        s,c=zroute['along'],zroute['across']
        original_arc=zroute['arc_m']
        back=np.searchsorted(original_arc, original_arc[-1]-20000.)
        heading=np.array([s[-1]-s[back],c[-1]-c[back]],float)
        heading/=np.linalg.norm(heading)
        # Carry the regional upper slope beyond the oblique edge at both lateral
        # survey lines. Read back every additional station on the native ocean.
        s=np.r_[s,s[-1]+45000.*heading[0]];c=np.r_[c,c[-1]+45000.*heading[1]]
        control_arc=np.r_[original_arc,original_arc[-1]+45000.]
        q=np.arange(0,control_arc[-1],250.)
        a=np.interp(q,control_arc,s);b=np.interp(q,control_arc,c)
        for v in [a,b]:
            filt=gaussian_filter1d(v,16.,mode='nearest')
            v+=ease((q-2500)/4000)*ease((q[-1]-q)/6000)*(filt-v)
        self.native=(np.array([self.end,self.c])+np.column_stack([a,b])@self.basis)@np.linalg.inv(self.mat)+self.face
        lat,lon=tf.latlon(*self.native.T)
        self.xy=project(lat,lon)
        self.arc=geodesic(lat,lon)
        self.tree=cKDTree(self.xy)
        tangent=np.gradient(self.xy,axis=0);tangent/=np.linalg.norm(tangent,axis=1)[:,None]
        self.normal=np.stack((-tangent[:,1],tangent[:,0]),axis=-1)
        sg,cg=zregion['along'],zregion['across']
        clearance=map_coordinates(zregion['clearance'],[(b-cg[0])/(cg[1]-cg[0]),(a-sg[0])/(sg[1]-sg[0])],order=1)
        self.clearance=clearance
        broad=np.flatnonzero(clearance<60000)[-1]
        breaks=np.flatnonzero((np.arange(len(a))>broad)&(clearance>=100000))
        assert len(breaks) and self.arc[-1]-self.arc[breaks[0]]>15000
        self.br=self.arc[breaks[0]]
        self.width=np.minimum(6050.+14500.*ease(self.arc/self.br),np.maximum(2000.,.72*clearance))
        self.width[:8]=6050.
        self.support=np.maximum(self.width*1.45,np.minimum(62000.,clearance*.83)*ease((self.arc-self.br+145000)/110000))
        self.bounds=np.r_[self.xy.min(axis=0)-64000,self.xy.max(axis=0)+64000]
        self.seam=old['bed_m'][:,-1]
        self.prev=old['bed_m'][:,-2]
        self.valid=np.isfinite(self.seam)
        self.fixed=old['across_m'][self.valid]
        self.dz=np.where(np.isfinite(self.prev[self.valid]),self.seam[self.valid]-self.prev[self.valid],-.25)
    def chart(self,x,y):
        lat,lon=inverse(x,y)
        nat=(np.stack((lat,lon),axis=-1)-self.geo)@np.linalg.inv(self.ll)+self.face
        ac=(nat-self.face)@self.mat
        return nat,ac
    def evaluate(self,x,y):
        points=np.stack(np.broadcast_arrays(x,y),axis=-1)
        dist,idx=self.tree.query(points,distance_upper_bound=65000.)
        idx=np.minimum(idx,len(self.arc)-1)
        off=np.sum((points-self.xy[idx])*self.normal[idx],axis=-1)
        st=self.arc[idx]
        # Interpolate chainage along the local tangent to prevent index-sized height terraces.
        tang=np.stack((self.normal[idx,1],-self.normal[idx,0]),axis=-1)
        st=st+np.sum((points-self.xy[idx])*tang,axis=-1)
        native,ac=self.chart(x,y)
        dx=ac[...,0]-self.end
        # The shelf edge is an oblique, gently curved regional front crossing
        # the trough and both unscoured flanks. Outside it the slope steepens.
        front=self.br+12000*np.sin(off/33000)+.10*off
        beyond=st-front
        roll=ease((st-1000)/18000)
        shelf=-174.-.00007*st-7.*np.tanh(st/9500.)
        shelf+=roll*(2.8*np.sin(st/61000+off/16500)+1.2*np.cos(off/9100-st/27000))
        # Integrated change in dip across a six-kilometre shelf-break zone.
        ramp=np.clip((beyond+3000.)/6000.,0.,1.)
        shelf-=.012*(3000*ramp*ramp+np.maximum(beyond-3000.,0.))
        depth=20.+126*ease(st/self.br)+roll*(5*np.sin(st/62000))
        radius=self.width[idx]*(1.+.06*np.tanh(off/5000.)*np.sin(st/34000.))
        scour=depth*(1-ease((abs(off)/radius-.25)/.75))
        core=shelf-scour
        # Original signed edge values and first derivatives govern both the old
        # floor and both shoulders, including the original asymmetric details.
        seam=np.interp(ac[...,1],self.fixed,self.seam[self.valid])
        deriv=np.interp(ac[...,1],self.fixed,self.dz)
        blend=ease(dx/4500.)
        bed=(1-blend)*(seam+np.maximum(dx,0)*deriv/250.)+blend*core
        domain=(dist<=self.support[idx]) & (st<=self.arc[-1]) & (st>=0) & (dx>=0)
        # The local chart folds back after its long crossing. Apply start-face
        # limits only locally. Its offshore bends keep their complete width.
        initial=(st<4500)
        domain &= ~initial | ((ac[...,1]>=self.fixed[0]-(st*.35)) & (ac[...,1]<=self.fixed[-1]+st*.35))
        return native,domain,bed,shelf,st,off,idx
