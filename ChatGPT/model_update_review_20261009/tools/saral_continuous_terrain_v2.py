"""Continuous spherical Saral section consumer with certified nearest arcs.

The accepted main course consists of short great-circle segments. KD candidates
are accepted only when a chord-distance bound excludes every omitted segment;
ambiguous queries expand the candidate set. Dry output is a source-stage land
constraint, not an assertion that regional land has already been rebuilt.
"""
import numpy as np
from scipy.spatial import cKDTree
from carrand_bounded_job_v1 import ROOT,load_json,file_identity
import inventory_carrand_v4 as inv


class SaralMainTerrain:
    def __init__(self, approval_path):
        self.approval=load_json(approval_path)
        if not self.approval['approved']:raise ValueError('Main-section approval required')
        for key in ('control','payload'):
            r=self.approval[key]
            if file_identity(ROOT/r['path'])['sha256']!=r['sha256']:raise ValueError('Accepted input changed')
        self.record=load_json(ROOT/self.approval['control']['path'])
        with np.load(ROOT/self.approval['payload']['path'],allow_pickle=False) as f:self.data={k:f[k] for k in f.files}
        world,frame=inv.geometry(load_json(ROOT/self.record['inputs']['geometry']['path']))
        self.radius=world.planet.radius_m/1000;self.transform=frame.transform
        p=self.xyz(*self.data['native_yx'].T)
        self.a=p[:-1];self.b=p[1:];dot=np.einsum('ij,ij->i',self.a,self.b)
        self.normal=np.cross(self.a,self.b);norm=np.linalg.norm(self.normal,axis=1)
        if np.any(norm<=0):raise ValueError('Zero segment')
        self.normal/=norm[:,None];self.theta=np.arctan2(norm,dot)
        self.tangent=np.cross(self.normal,self.a)
        self.mid=(self.a+self.b);self.mid/=np.linalg.norm(self.mid,axis=1)[:,None]
        self.tree=cKDTree(self.mid);self.max_half_chord=float((2*np.sin(self.theta/4)).max())

    def xyz(self,y,x):
        y,x=np.broadcast_arrays(np.asarray(y,float),np.asarray(x,float));t=self.transform
        lat=np.radians(t[3]+t[4]*x+t[5]*y);lon=np.radians(t[0]+t[1]*x+t[2]*y)
        return np.stack([np.cos(lat)*np.cos(lon),np.cos(lat)*np.sin(lon),np.sin(lat)],axis=-1)

    def native(self,p):
        t=self.transform;lat=np.degrees(np.arctan2(p[...,2],np.hypot(p[...,0],p[...,1])));lon=np.degrees(np.arctan2(p[...,1],p[...,0]))
        invm=np.linalg.inv([[t[2],t[1]],[t[5],t[4]]])
        return (invm@np.stack([lon-t[0],lat-t[3]]).reshape(2,-1)).reshape((2,*lat.shape))

    def nearest(self,points):
        points=np.asarray(points,float).reshape(-1,3)
        if len(points)>32768:raise ValueError('Bounded query required')
        out_i=np.empty(len(points),np.int32);out_f=np.empty(len(points));out_d=np.empty(len(points));out_signed=np.empty(len(points));used=np.empty(len(points),np.int32)
        pending=np.arange(len(points));k=min(8,len(self.a))
        while len(pending):
            mid_d,idx=self.tree.query(points[pending],k=k,workers=1)
            pp=points[pending,None,:];aa=self.a[idx];tt=self.tangent[idx]
            angle=np.clip(np.arctan2(np.sum(pp*tt,axis=-1),np.sum(pp*aa,axis=-1)),0,self.theta[idx])
            foot=np.cos(angle)[...,None]*aa+np.sin(angle)[...,None]*tt
            chord=np.linalg.norm(pp-foot,axis=-1);best=np.argmin(chord,axis=1);rows=np.arange(len(pending));bc=chord[rows,best]
            # Every omitted midpoint is >= the kth midpoint distance away.
            certified=np.ones(len(pending),bool) if k==len(self.a) else mid_d[:,-1]-self.max_half_chord>bc+1e-14
            take=pending[certified];ii=idx[rows,best][certified];an=angle[rows,best][certified]
            dist=2*self.radius*np.arcsin(np.clip(bc[certified]/2,0,1))
            sign=np.sign(np.einsum('ij,ij->i',points[take],self.normal[ii]))
            out_i[take]=ii;out_f[take]=an/self.theta[ii];out_d[take]=dist;out_signed[take]=dist*sign;used[take]=k
            pending=pending[~certified];k=min(k*4,len(self.a))
        return dict(segment=out_i,fraction=out_f,distance_km=out_d,signed_distance_km=out_signed,candidates=used)

    def sample_xyz(self,points):
        points=np.asarray(points,float);shape=points.shape[:-1];p=points.reshape(-1,3)
        if not np.isfinite(p).all():raise ValueError('Finite points required')
        nearest=self.nearest(p);i=nearest['segment'];f=nearest['fraction'];r=nearest['distance_km'];left=nearest['signed_distance_km']>=0
        def value(key):
            a=self.data[key];return a[i]*(1-f)+a[i+1]*f
        water=value('water_m');depth=value('depth_m');width=value('width_km');half=width/2
        terrace=value('terrace_km')*np.where(left,1.,.8)
        rise=np.where(left,value('left_rim_above_water_m'),value('right_rim_above_water_m'))
        angle=np.where(left,value('left_angle_deg'),value('right_angle_deg'))
        wall=(rise-18)/np.tan(np.radians(angle))/1000
        # Resolve only floating-point ambiguity at the exact shore (1 micrometre).
        # This avoids wet points with zero representable depth; it is not a
        # physical change to the approved river width.
        r=np.where(np.abs(r-half)<=1e-9,half,r)
        wet=r<half;bank=(r>=half)&(r<=half+terrace+wall)
        bottom=water-depth*np.clip((half-r)/(.62*half),0,1)
        land=water+np.where(r<=half+terrace,18*(r-half)/terrace,18+(r-half-terrace)*1000*np.tan(np.radians(angle)))
        land=np.where(bank,land,np.nan)
        result=dict(kind=np.where(wet,1,np.where(bank,2,0)).astype(np.uint8),water_m=np.where(wet,water,np.nan),bed_m=np.where(wet,bottom,np.nan),
            minimum_land_m=land,centre_water_m=water,centre_depth_m=depth,centre_bed_m=water-depth,width_km=width,rim_above_water_m=rise,
            rim_distance_km=half+terrace+wall,**nearest)
        return {k:v.reshape(shape) for k,v in result.items()}

    def sample_native(self,y,x):return self.sample_xyz(self.xyz(y,x))

    def offset_points(self,indices,offset_km):
        """Offsets normal to the segment at an accepted station (left positive)."""
        indices=np.asarray(indices);off=np.asarray(offset_km);ii=np.minimum(indices,len(self.a)-1)
        p=self.xyz(*self.data['native_yx'][indices].T)
        return np.cos(off/self.radius)[...,None]*p+np.sin(off/self.radius)[...,None]*self.normal[ii]
