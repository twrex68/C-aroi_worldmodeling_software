"""Continuous display/source interface for a proposed surrounding-valley field."""
import numpy as np
from scipy.ndimage import map_coordinates
from carrand_bounded_job_v1 import ROOT,load_json,file_identity
from build_saral_valley_context_v1 import project

class ValleyGrade:
    def __init__(self,terrain,control):
        self.t=terrain;self.record=load_json(control);assert self.record['passed'];r=self.record['payload'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
        with np.load(ROOT/r['path'],allow_pickle=False) as f:amplitude=f['amplitude_m']
        r=self.record['inputs']['context'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256'];self.context=load_json(ROOT/r['path']);r=self.context['payload'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
        with np.load(ROOT/r['path'],allow_pickle=False) as f:
            self.x=f['x_km'];self.y=f['y_km'];self.c=f['centre_xyz'];self.e=f['east_xyz'];self.n=f['north_xyz'];weight=f['feature_weight']
        self.per_feature_amplitude=np.divide(amplitude,weight,out=np.zeros_like(amplitude),where=weight>1e-12)
        self.step=self.context['grid']['step_km']

    def sample_xyz(self,points):
        t=self.t;z=t.mapped_relief.cut_xyz(points);en=project(points,self.c,self.e,self.n,t.saral.radius)
        amp=map_coordinates(self.per_feature_amplitude,[(en[:,1]-self.y[0])/self.step,(en[:,0]-self.x[0])/self.step],order=1,mode='constant',cval=0)*z['feature_weight']
        delta=amp*(1-z['bank_influence']);delta=np.minimum(delta,np.maximum(z['cut_m']-z['land_m'],0))
        y,x=t.saral.native(points);box=t.bank_source_bbox;code=t.bank_source_code[np.rint(y).astype(int)-box[0],np.rint(x).astype(int)-box[2]]
        locked=z['wet']|z['bank_core']|((code&8)>0)|((code&16)>0)|(z['feature_weight']==0)
        delta=np.where(locked,0,delta)
        return dict(graded_m=z['cut_m']-delta,additional_lowering_m=delta,**z)
