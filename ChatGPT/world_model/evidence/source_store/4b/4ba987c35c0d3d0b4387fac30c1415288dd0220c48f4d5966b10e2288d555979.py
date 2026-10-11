"""Apply the author-approved local mapped-relief cuts as dry source targets."""
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json
from carrand_saral_terrain_reader_v8 import SaralSystemTerrain as PriorTerrain
from saral_mapped_relief_v1 import MappedRelief

class SaralSystemTerrain(PriorTerrain):
    def __init__(self,manifest):
        super().__init__(manifest);inp=self.record['inputs'];ap=load_json(ROOT/inp['feature_fit_approval']['path'])
        if not ap['approved']:raise ValueError('Author cut approval required')
        self.mapped_relief=MappedRelief(self,ROOT/inp['feature_fit_diagnostics']['path'])

    def sample_native(self,y,x):
        y,x=np.broadcast_arrays(np.asarray(y,float),np.asarray(x,float));shape=y.shape;y=y.ravel();x=x.ravel();out=super().sample_native(y,x)
        applied=np.zeros(len(y),bool);weight=np.zeros(len(y));relief=np.zeros(len(y));selected=np.flatnonzero((out['kind']==0)&(out['bank_contributors']>0))
        for st in range(0,len(selected),1024):
            q=selected[st:st+1024];r,w=self.mapped_relief.sample_native(y[q],x[q]);weight[q]=w;relief[q]=r
            use=(w>0)&~out['bank_requires_mean_fit'][q]&~out['bank_source_unclassified'][q];v=q[use]
            out['bank_target_m'][v]=out['bank_shape_target_m'][v]+(1-out['bank_influence'][v])*r[use]
            out['bank_requires_feature_fit'][v]=False;applied[v]=True
        out['bank_feature_fit_applied']=applied;out['mapped_relief_weight']=weight;out['mapped_source_relief_m']=relief
        return {k:v.reshape(shape) for k,v in out.items()}
