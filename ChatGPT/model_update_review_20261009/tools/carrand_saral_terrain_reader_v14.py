"""Fill only the six earlier Carrand pocket cells missing from both bed readers."""
import numpy as np
from carrand_bounded_job_v1 import load_json
from launch_carrand_scoped_worker_v5 import bound
from carrand_saral_terrain_reader_v13 import SaralSystemTerrain as PriorTerrain


class SaralSystemTerrain(PriorTerrain):
    def __init__(self,manifest):
        super().__init__(manifest)
        self.pocket=load_json(bound(self.record['inputs']['carrand_pocket_bed']))
        if not self.pocket['passed'] or self.pocket['feature_code']!=1:raise ValueError('Carrand pocket support is not passing')
        with np.load(bound(self.pocket['payload']),allow_pickle=False) as f:
            self.pocket_y=f['native_y'];self.pocket_x=f['native_x'];self.pocket_depth=f['depth_m'];self.pocket_cells=f['pocket_native_yx']

    def sample_native(self,y,x):
        y,x=np.broadcast_arrays(np.asarray(y,float),np.asarray(x,float))
        out=super().sample_native(y,x)
        iy=np.rint(y).astype(np.int64);ix=np.rint(x).astype(np.int64)
        use=(iy==2090)&(ix>=4328)&(ix<=4333)&(y>self.pocket_y[0])&(x>self.pocket_x[0])&(x<self.pocket_x[-1])
        if not use.any():return out
        if np.any(out['kind'][use]!=0) or np.any(np.isfinite(out['minimum_land_m'][use])) or np.any(out['bank_contributors'][use]>0) or out['valley_grade_applied'][use].any():
            raise ValueError('Pocket extension would replace a pre-existing physical control')
        n=self.pocket['subdivisions_per_native_cell'];fy=(y[use]-self.pocket_y[0])*n;fx=(x[use]-self.pocket_x[0])*n
        r=np.minimum(np.floor(fy).astype(int),len(self.pocket_y)-2);c=np.minimum(np.floor(fx).astype(int),len(self.pocket_x)-2)
        vy=fy-r;vx=fx-c;g=self.pocket_depth
        depth=(1-vy)*((1-vx)*g[r,c]+vx*g[r,c+1])+vy*((1-vx)*g[r+1,c]+vx*g[r+1,c+1])
        if not np.isfinite(depth).all() or np.any(depth<=0):raise ValueError('Invalid pocket depth')
        out['kind'][use]=1;out['feature_id'][use]=1;out['water_m'][use]=self.pocket['surface_m']
        out['depth_m'][use]=depth;out['solid_m'][use]=self.pocket['surface_m']-depth
        return out
