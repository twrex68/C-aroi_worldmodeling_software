"""Paired tributary/main wet confluence proposal on exact accepted courses.

This wet-only study does not replace the combined terrain reader or imply
finished banks. Exclusive channel regions are exact; overlap beds use the deeper envelope. Reference water blends with weights
vanishing at each opposing shore. Junction centre is retained; nearby main
centre depths can increase slightly where the tributary bed is lower.
"""
import numpy as np
from scipy.spatial import cKDTree
from saral_continuous_terrain_v2 import SaralMainTerrain


class SaralBranchTerrain(SaralMainTerrain):
    def __init__(self,data,main):
        self.data=data;self.radius=main.radius;self.transform=main.transform
        p=self.xyz(*data['native_yx'].T);self.a=p[:-1];self.b=p[1:]
        self.normal=np.cross(self.a,self.b);norm=np.linalg.norm(self.normal,axis=1)
        if np.any(norm<=0):raise ValueError('Zero tributary segment')
        self.normal/=norm[:,None];self.theta=np.arctan2(norm,np.einsum('ij,ij->i',self.a,self.b))
        self.tangent=np.cross(self.normal,self.a);self.mid=self.a+self.b;self.mid/=np.linalg.norm(self.mid,axis=1)[:,None]
        self.tree=cKDTree(self.mid);self.max_half_chord=float((2*np.sin(self.theta/4)).max())


class SaralConfluence:
    def __init__(self,parent,branch):self.parent=parent;self.branch=branch

    def sample_xyz(self,points):
        a=self.parent.sample_xyz(points);b=self.branch.sample_xyz(points)
        aw=a['kind']==1;bw=b['kind']==1;both=aw&bw
        water=np.where(aw,a['water_m'],b['water_m']);depth=np.where(aw,a['water_m']-a['bed_m'],b['water_m']-b['bed_m'])
        qa=np.clip(a['distance_km']/(a['width_km']/2),0,1);qb=np.clip(b['distance_km']/(b['width_km']/2),0,1)
        # Snap only roundoff near the exact parent centre (one micrometre).
        qa=np.where(a['distance_km']<=1e-9,0,qa)
        wa=(1-qa)**2;wb=(1-qb)**2*qa**2;fraction=np.divide(wb,wa+wb,out=np.zeros_like(wb),where=(wa+wb)>0)
        f=fraction[both];water[both]=(1-f)*a['water_m'][both]+f*b['water_m'][both]
        # Preserve the lower incoming bed instead of averaging a submerged
        # shoulder across the tributary's approach to the main thalweg.
        depth[both]=water[both]-np.minimum(a['bed_m'][both],b['bed_m'][both])
        wet=aw|bw;water=np.where(wet,water,np.nan);depth=np.where(wet,depth,np.nan)
        return dict(wet=wet,parent_wet=aw,branch_wet=bw,overlap=both,water_m=water,depth_m=depth,bed_m=water-depth,branch_fraction=np.where(both,fraction,np.where(bw,1.,0.)))
