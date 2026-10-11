"""Accepted rank-specific tributary bank profiles on spherical courses.

The wet-only paired reader inherited the main river terrace height (18 m).
This dry-bank consumer uses the accepted tributary control (12, 8 or 4 m).
Dry outputs are source targets; no protected terrain or plain mean is changed.
"""
import numpy as np
from saral_confluence_reader_v2 import SaralBranchTerrain as WetBranch

class SaralBranchBanks(WetBranch):
    def __init__(self,data,main,row):
        super().__init__(data,main);self.row=row;self.terrace_height=float(row['dry_terrace_height_m'])

    def sample_xyz(self,points):
        out=super().sample_xyz(points);shape=out['kind'].shape;i=out['segment'];f=out['fraction'];r=out['distance_km'];left=out['signed_distance_km']>=0
        def value(key):return self.data[key][i]*(1-f)+self.data[key][i+1]*f
        half=out['width_km']/2;terrace=value('terrace_km')*np.where(left,1.,.8);rise=out['rim_above_water_m'];angle=np.where(left,value('left_angle_deg'),value('right_angle_deg'));h=self.terrace_height
        wall=(rise-h)/np.tan(np.radians(angle))/1000;rim=half+terrace+wall;r=np.where(abs(r-half)<=1e-9,half,r);r=np.where(abs(r-rim)<=1e-9,rim,r)
        bank=(r>=half)&(r<=rim);height=np.where(r<=half+terrace,h*(r-half)/terrace,h+(r-half-terrace)*1000*np.tan(np.radians(angle)))
        out['kind']=np.where(out['kind']==1,1,np.where(bank,2,0)).astype(np.uint8);out['minimum_land_m']=np.where(bank,out['centre_water_m']+height,np.nan);out['rim_distance_km']=rim;out['terrace_height_m']=np.full(shape,h)
        return out
