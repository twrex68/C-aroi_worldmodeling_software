"""Compose the approved tributary wet network with exact lake/island priority."""
import numpy as np
from scipy.ndimage import map_coordinates
from carrand_bounded_job_v1 import ROOT
from carrand_saral_terrain_reader_v6 import SaralSystemTerrain as PriorTerrain
from saral_wet_network_v2 import SaralWetNetwork

class SaralSystemTerrain(PriorTerrain):
    def __init__(self,manifest):
        super().__init__(manifest)
        self.network=SaralWetNetwork(self.saral,ROOT/self.record['inputs']['tributaries']['path'])

    def sample_native(self,y,x):
        y,x=np.broadcast_arrays(np.asarray(y,float),np.asarray(x,float));shape=y.shape;y=y.ravel();x=x.ravel();out=super().sample_native(y,x)
        count=np.zeros(len(y),np.uint8);updated=np.zeros(len(y),bool)
        # Keep base lakes, northern water, Falls and island land authoritative.
        sel=np.flatnonzero((out['kind']==0)|(out['feature_id']==6))
        for start in range(0,len(sel),1024):
            q=sel[start:start+1024];z=self.network.sample_native(y[q],x[q]);count[q]=z['wet_count']
            if z['unexpected_overlap'].any() or z['multiway_overlap'].any():raise ValueError('Unresolved network overlap')
            # Main-only values include the separately accepted lake-mouth apron.
            use=z['wet']&((z['owner']>0)|(z['wet_count']>1));v=q[use]
            out['kind'][v]=1;out['feature_id'][v]=np.where(z['owner'][use]==0,6,1000+z['owner'][use]);out['water_m'][v]=z['water_m'][use];out['solid_m'][v]=z['bed_m'][use];out['depth_m'][v]=z['depth_m'][use]
            out['minimum_land_m'][v]=np.nan;out['bank_target_m'][v]=np.nan;out['bank_override'][v]=False;updated[v]=True
            out['regional_support_m'][v]=map_coordinates(self.coarse,[(y[v]-self.origin[0])/self.step,(x[v]-self.origin[1])/self.step],order=1,mode='nearest')
        out['network_wet_count']=count;out['network_updated']=updated
        return {k:v.reshape(shape) for k,v in out.items()}
