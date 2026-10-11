"""Full accepted Saral wet network with explicit unexpected-contact diagnostics.

The input course tree is composed only at parent/child overlaps. This consumer
retains the accepted paired lower bed envelope and reference-water blend.
Its caps bound every short spherical arc, including channel half-width.
"""
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity
from saral_confluence_reader_v2 import SaralBranchTerrain

class SaralWetNetwork:
    def __init__(self,main,control):
        self.main=main;self.record=load_json(control)
        if not self.record['approved']:raise ValueError('Approved tributary control required')
        r=self.record['payload']
        if file_identity(ROOT/r['path'])['sha256']!=r['sha256']:raise ValueError('Tributary payload changed')
        with np.load(ROOT/r['path'],allow_pickle=False) as f:data={k:f[k] for k in f.files}
        self.models=[main];self.ids=['saral.main'];self.parents=[-1];self.rows=[None]
        for row in self.record['branches']:
            pre=row['payload_prefix']+'_';a={k[len(pre):]:v for k,v in data.items() if k.startswith(pre)}
            self.parents.append(self.ids.index(row['parent']));self.models.append(SaralBranchTerrain(a,main));self.ids.append(row['id']);self.rows.append(row)
        self.caps=[]
        for m in self.models:
            p=m.xyz(*m.data['native_yx'].T);centre=p.sum(axis=0);centre/=np.linalg.norm(centre)
            radius=float(np.max(2*np.arcsin(np.clip(np.linalg.norm(p-centre,axis=1)/2,0,1)))+m.theta.max()/2+np.max(m.data['width_km'])/(2*main.radius)+1e-10)
            self.caps.append((centre,np.cos(radius)))
        self.parents=np.asarray(self.parents)

    def sample_xyz(self,points):
        points=np.asarray(points,float);shape=points.shape[:-1];p=points.reshape(-1,3);n=len(p)
        if n>32768 or not np.isfinite(p).all():raise ValueError('Finite bounded network query required')
        count=np.zeros(n,np.uint8);owners=np.full((n,2),-1,np.int16);water=np.full((n,2),np.nan);bed=water.copy();q=water.copy()
        for k,(m,(centre,coscap)) in enumerate(zip(self.models,self.caps)):
            idx=np.flatnonzero(p@centre>=coscap)
            if not len(idx):continue
            for start in range(0,len(idx),512):
                sub=idx[start:start+512]
                raw=m.sample_xyz(p[sub]);wet=raw['kind']==1;sel=sub[wet];slot=count[sel].copy();count[sel]+=1;valid=slot<2;sel=sel[valid];slot=slot[valid]
                owners[sel,slot]=k;water[sel,slot]=raw['water_m'][wet][valid];bed[sel,slot]=raw['bed_m'][wet][valid]
                d=raw['distance_km'][wet][valid];qq=np.clip(d/(raw['width_km'][wet][valid]/2),0,1);qq[d<=1e-9]=0;q[sel,slot]=qq
        both=count==2;allowed=both&(self.parents[np.maximum(owners[:,1],0)]==owners[:,0]);unexpected=both&~allowed
        w=water[:,0].copy();z=bed[:,0].copy();fraction=np.zeros(n)
        qa=q[allowed,0];qb=q[allowed,1];wa=(1-qa)**2;wb=(1-qb)**2*qa**2;f=np.divide(wb,wa+wb,out=np.zeros_like(wb),where=(wa+wb)>0)
        w[allowed]=(1-f)*water[allowed,0]+f*water[allowed,1];z[allowed]=np.minimum(bed[allowed,0],bed[allowed,1]);fraction[allowed]=f
        # Refuse ambiguous overlaps in numeric output; report their locations.
        invalid=unexpected|(count>2);w[invalid]=np.nan;z[invalid]=np.nan
        result=dict(wet=count>0,water_m=w,bed_m=z,depth_m=w-z,wet_count=count,owner=owners[:,0],secondary_owner=owners[:,1],unexpected_overlap=unexpected,multiway_overlap=count>2,branch_fraction=fraction)
        return {k:v.reshape(shape) for k,v in result.items()}

    def sample_native(self,y,x):return self.sample_xyz(self.main.xyz(y,x))
