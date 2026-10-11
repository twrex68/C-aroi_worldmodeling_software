"""Reproduce the reviewed mapped-relief source, without final-terrain claims."""
import numpy as np
from scipy.ndimage import map_coordinates
from carrand_bounded_job_v1 import ROOT,load_json,file_identity

class MappedRelief:
    def __init__(self,terrain,diagnostics):
        self.t=terrain
        d=load_json(diagnostics)
        r=d['inputs']['regional'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
        with np.load(ROOT/r['path'],allow_pickle=False) as f:self.oldbase=f['coarse_reference_base_m']
        r=d['inputs']['reference'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
        self.reference=np.load(ROOT/r['path'],mmap_mode='r',allow_pickle=False)

    def sample_native(self,y,x):
        y,x=np.broadcast_arrays(np.asarray(y,float),np.asarray(x,float));shape=y.shape;y=y.ravel();x=x.ravel();t=self.t
        if not len(y):return np.empty(shape),np.empty(shape)
        lo=np.floor([y.min(),x.min()]).astype(int)-2;hi=np.ceil([y.max(),x.max()]).astype(int)+3
        box=t.bank_source_bbox
        if lo[0]<box[0] or lo[1]<box[2] or hi[0]>box[1] or hi[1]>box[3]:raise ValueError('Mapped-relief query outside certified ownership')
        if np.prod(hi-lo)>500000:raise ValueError('Batch mapped-relief queries to keep the source window bounded')
        ny,nx=np.meshgrid(np.arange(lo[0],hi[0]),np.arange(lo[1],hi[1]),indexing='ij')
        kind=t.bank_source_code[ny-box[0],nx-box[2]]&7
        old=map_coordinates(self.oldbase,[(ny-t.origin[0])/t.step,(nx-t.origin[1])/t.step],order=1,mode='nearest')
        new=map_coordinates(t.coarse,[(ny-t.origin[0])/t.step,(nx-t.origin[1])/t.step],order=1,mode='nearest')
        raw=self.reference[ny,nx].astype(float);carried=raw+np.maximum(new-old,0)
        relief=np.where(kind==2,carried-new,0)
        r=map_coordinates(relief,[y-lo[0],x-lo[1]],order=1,mode='nearest')
        w=map_coordinates((kind==2).astype(float),[y-lo[0],x-lo[1]],order=1,mode='nearest')
        return r.reshape(shape),w.reshape(shape)

    def sample_xyz(self,points):return self.sample_native(*self.t.saral.native(points))

    def cut_xyz(self,points):
        z=self.t.bank_join.sample_xyz(points);r,w=self.sample_xyz(points)
        source=z['regional_m']+r
        cut=np.where(z['bank_influence']>0,z['land_m']+(1-z['bank_influence'])*r,source)
        return dict(source_m=source,cut_m=np.where(z['wet'],z['solid_m'],cut),relief_m=r,feature_weight=w,**z)
