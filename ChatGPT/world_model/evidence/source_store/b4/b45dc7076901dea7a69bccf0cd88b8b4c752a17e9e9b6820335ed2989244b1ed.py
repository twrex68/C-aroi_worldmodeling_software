"""Compose accepted Saral sections with existing water and island geometry.

Existing approved water/island fields have priority. Dry canyon banks produce
minimum-land source controls; they must not be painted onto a final elevation
array or used to override protected features or held plain means.
"""
import numpy as np
from scipy.ndimage import map_coordinates
from carrand_bounded_job_v1 import ROOT,load_json,file_identity
from carrand_water_terrain_reader_v1 import WaterTerrain
from saral_continuous_terrain_v2 import SaralMainTerrain


class SaralSystemTerrain:
    def __init__(self,manifest):
        self.record=load_json(manifest)
        for row in self.record['inputs'].values():
            if file_identity(ROOT/row['path'])['sha256']!=row['sha256']:raise ValueError('Input identity changed')
        inp=self.record['inputs'];self.base=WaterTerrain(ROOT/inp['water_terrain']['path'])
        self.saral=SaralMainTerrain(ROOT/inp['saral_approval']['path'])
        with np.load(ROOT/inp['regional_support']['path'],allow_pickle=False) as a:
            self.coarse=a['coarse_plain_datum_m'];self.origin=a['native_origin_yx']
        self.step=load_json(ROOT/inp['scaffold']['path'])['parameters']['coarse_step_native_cells']
        line=self.saral.data['native_yx'];self.lo=line.min(axis=0)-40;self.hi=line.max(axis=0)+40

    def sample_native(self,y,x):
        y,x=np.broadcast_arrays(np.asarray(y,float),np.asarray(x,float));shape=y.shape;y=y.ravel();x=x.ravel()
        out=self.base.sample_native(y,x);minimum=np.full(len(y),np.nan);support=np.full(len(y),np.nan)
        sel=np.flatnonzero((y>=self.lo[0])&(y<=self.hi[0])&(x>=self.lo[1])&(x<=self.hi[1])&(out['kind']==0))
        for start in range(0,len(sel),8192):
            q=sel[start:start+8192];r=self.saral.sample_native(y[q],x[q]);wet=r['kind']==1;v=q[wet]
            out['kind'][v]=1;out['feature_id'][v]=6;out['water_m'][v]=r['water_m'][wet];out['solid_m'][v]=r['bed_m'][wet];out['depth_m'][v]=r['water_m'][wet]-r['bed_m'][wet]
            bank=r['kind']==2;minimum[q[bank]]=r['minimum_land_m'][bank]
            regional=map_coordinates(self.coarse,[(y[q]-self.origin[0])/self.step,(x[q]-self.origin[1])/self.step],order=1,mode='nearest').astype(float)
            support[q]=regional
            # Smooth source-control extension outside the accepted rim. This
            # demands locality, not an adopted choice of final mainland relief.
            run=r['distance_km']-r['rim_distance_km'];join=(run>0)&(run<self.record['land_join_km'])
            u=np.clip(run/self.record['land_join_km'],0,1);weight=1-u*u*(3-2*u)
            target=regional+weight*(r['centre_water_m']+r['rim_above_water_m']-regional)
            minimum[q[join]]=target[join]
        out['minimum_land_m']=minimum;out['regional_support_m']=support
        return {k:v.reshape(shape) for k,v in out.items()}
