"""Compose accepted dry-bank shapes with wet geometry and explicit source ownership.

Plain targets and local relief fitting are distinct. No feature is assigned a
plain target; unknown ownership and held mean controls remain explicit gates.
"""
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity
from carrand_saral_terrain_reader_v7 import SaralSystemTerrain as PriorTerrain
from saral_bank_join_reader_v1 import SaralBankJoin
class SaralSystemTerrain(PriorTerrain):
    def __init__(self,manifest):
        super().__init__(manifest);inp=self.record['inputs'];ap=load_json(ROOT/inp['bank_join_approval']['path'])
        if not ap['approved']:raise ValueError('Bank join approval required')
        r=ap['control']
        if file_identity(ROOT/r['path'])['sha256']!=r['sha256']:raise ValueError('Approved bank control changed')
        c=load_json(ROOT/r['path'])
        for a,b in [('main','width_revision'),('tributaries','tributaries'),('regional_support','regional_support'),('scaffold','scaffold')]:
            if c['inputs'][a]['sha256']!=inp[b]['sha256']:raise ValueError('Approved bank input changed: '+a)
        self.bank_join=SaralBankJoin(self.network,self.coarse,self.origin,self.step,c['parameters']);self.bank_source_record=load_json(ROOT/inp['bank_source_ownership']['path']);r=self.bank_source_record['payload']
        if file_identity(ROOT/r['path'])['sha256']!=r['sha256']:raise ValueError('Bank ownership changed')
        with np.load(ROOT/r['path'],allow_pickle=False) as f:self.bank_source_code=f['source_code']
        self.bank_source_bbox=self.bank_source_record['bbox']
    def sample_native(self,y,x):
        y,x=np.broadcast_arrays(np.asarray(y,float),np.asarray(x,float));shape=y.shape;y=y.ravel();x=x.ravel();out=super().sample_native(y,x);n=len(y)
        additions=dict(bank_shape_target_m=np.full(n,np.nan),bank_influence=np.zeros(n),bank_core=np.zeros(n,bool),bank_contributors=np.zeros(n,np.uint8),bank_source_kind=np.zeros(n,np.uint8),bank_source_protected=np.zeros(n,bool),bank_mean_held=np.zeros(n,bool),bank_requires_feature_fit=np.zeros(n,bool),bank_requires_mean_fit=np.zeros(n,bool),bank_source_unclassified=np.zeros(n,bool))
        dry=np.flatnonzero(out['kind']==0);box=self.bank_source_bbox
        for start in range(0,len(dry),1024):
            q=dry[start:start+1024];pts=self.saral.xyz(y[q],x[q]);in_cap=np.zeros(len(q),bool)
            for centre,coscap in self.bank_join.caps:in_cap|=pts@centre>=coscap
            q=q[in_cap];pts=pts[in_cap]
            if not len(q):continue
            z=self.bank_join.sample_xyz(pts);use=(z['bank_contributors']>0)&~z['wet'];v=q[use]
            if not len(v):continue
            iy=np.rint(y[v]).astype(int)-box[0];ix=np.rint(x[v]).astype(int)-box[2];inside=(iy>=0)&(ix>=0)&(iy<self.bank_source_code.shape[0])&(ix<self.bank_source_code.shape[1]);code=np.zeros(len(v),np.uint8);code[inside]=self.bank_source_code[iy[inside],ix[inside]];kind=code&7;held=(code&16)>0;direct=np.isin(kind,(1,3))&~held
            additions['bank_shape_target_m'][v]=z['land_m'][use];additions['bank_influence'][v]=z['bank_influence'][use];additions['bank_core'][v]=z['bank_core'][use];additions['bank_contributors'][v]=z['bank_contributors'][use];additions['bank_source_kind'][v]=kind;additions['bank_source_protected'][v]=(code&8)>0;additions['bank_mean_held'][v]=held;additions['bank_requires_feature_fit'][v]=kind==2;additions['bank_requires_mean_fit'][v]=held;additions['bank_source_unclassified'][v]=kind==0
            # Clear obsolete enclosing minima even where a local feature/mean
            # fit is required. Consumers must honor the explicit gates above.
            out['minimum_land_m'][v]=np.nan;out['bank_override'][v]=True;out['bank_target_m'][v]=np.where(direct,z['land_m'][use],np.nan);out['regional_support_m'][v]=z['regional_m'][use]
        out.update(additions);return {k:v.reshape(shape) for k,v in out.items()}
