"""Registered consumer of the accepted estuary and joining-bed control.

Original native water topology gates every query. Fixed fine water/islands are
left to the existing higher-priority consumer. New estuary water uses mean sea
only as a labelled design reference, not as a solved tide or flowing surface.
"""
import numpy as np
from scipy.ndimage import map_coordinates
from carrand_bounded_job_v1 import ROOT,load_json,file_identity


def payload(ref):
    path=ROOT/ref['path']
    if file_identity(path)['sha256']!=ref['sha256']:raise ValueError('Changed estuary payload')
    with np.load(path,allow_pickle=False) as f:return {k:f[k] for k in f.files}


class EstuaryBed:
    def __init__(self,base,approval_ref,support_ref):
        self.base=base
        for ref in (approval_ref,support_ref):
            if file_identity(ROOT/ref['path'])['sha256']!=ref['sha256']:raise ValueError('Changed estuary control')
        approval=load_json(ROOT/approval_ref['path']);support=load_json(ROOT/support_ref['path'])
        if not approval['approved']:raise ValueError('Local estuary bed approval required')
        if support['inputs']['approval']!=approval_ref:raise ValueError('Native topology bound to a different approval')
        self.data=payload(approval['payload']);native=payload(support['payload'])
        self.native_wet=native['native_wet'];self.bbox=native['native_bbox']
        a=self.data
        self.e=a['east_km'];self.n=a['north_km']
        if not np.all(np.diff(self.e)==1) or not np.all(np.diff(self.n)==1):raise ValueError('Expected registered 1 km design grid')
        self.valid=a['wet']&~a['unsupported_water']&np.isfinite(a['bed_m'])&(~a['held']|(np.abs(a['accepted_water_m'])<1))
        self.numerator=np.where(self.valid,a['bed_m'],0.)
        self.denominator=self.valid.astype(float)

    def sample_native(self,y,x):
        y,x=np.broadcast_arrays(np.asarray(y,float),np.asarray(x,float))
        if y.size>250000 or not np.isfinite(y).all() or not np.isfinite(x).all():raise ValueError('Finite bounded query required')
        shape=y.shape;y=y.ravel();x=x.ravel()
        e,n=self.base.native_to_en(y,x)
        # Spherical round trips must replay exact authored grid nodes without
        # introducing tiny interpolation changes into accepted float64 values.
        gx=e-self.e[0];gy=n-self.n[0]
        gx=np.where(np.abs(gx-np.rint(gx))<1e-8,np.rint(gx),gx)
        gy=np.where(np.abs(gy-np.rint(gy))<1e-8,np.rint(gy),gy)
        bounded=(gx>=0)&(gx<=len(self.e)-1)&(gy>=0)&(gy<=len(self.n)-1)
        ny=np.rint(y).astype(int)-self.bbox[0];nx=np.rint(x).astype(int)-self.bbox[2]
        native=(ny>=0)&(ny<self.native_wet.shape[0])&(nx>=0)&(nx<self.native_wet.shape[1])
        open_=np.zeros(len(y),bool);open_[native]=self.native_wet[ny[native],nx[native]]
        iy=np.clip(np.rint(gy).astype(int),0,len(self.n)-1);ix=np.clip(np.rint(gx).astype(int),0,len(self.e)-1)
        use=bounded&open_&self.valid[iy,ix]
        bed=np.full(len(y),np.nan);q=np.flatnonzero(use)
        if q.size:
            coords=[gy[q],gx[q]]
            w=map_coordinates(self.denominator,coords,order=1,mode='constant',cval=0)
            z=map_coordinates(self.numerator,coords,order=1,mode='constant',cval=0)
            if np.any(w<=0):raise ValueError('Selected estuary query lacks supported interpolation')
            bed[q]=z/w
            if np.any(bed[q]>=0) or not np.isfinite(bed[q]).all():raise ValueError('Estuary bed is not submerged below its design datum')
        return dict(supported=use.reshape(shape),bed_m=bed.reshape(shape),native_wet=open_.reshape(shape))
