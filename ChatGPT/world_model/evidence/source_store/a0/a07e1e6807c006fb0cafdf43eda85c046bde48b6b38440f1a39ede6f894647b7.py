"""Compose accepted varied bank targets without restoring superseded rims.

The inherited minimum_land_m field remains for compatibility. In changed
reaches bank_target_m is an explicit terrain target, not a lower bound: a
maximum with old terrain would undo the accepted plains openings. Production
source fitting, protection and held-plain means are separate requirements.
"""
import numpy as np
from scipy.ndimage import map_coordinates
from carrand_bounded_job_v1 import ROOT,load_json,file_identity
from carrand_saral_terrain_reader_v3 import SaralSystemTerrain as PriorTerrain
from saral_bank_preview_v1 import SaralBankPreview


class SaralSystemTerrain(PriorTerrain):
    def __init__(self,manifest):
        super().__init__(manifest)
        approval=load_json(ROOT/self.record['inputs']['bank_approval']['path'])
        if not approval['approved']:raise ValueError('Bank arrangement approval missing')
        row=approval['control']
        if file_identity(ROOT/row['path'])['sha256']!=row['sha256']:raise ValueError('Approved bank control changed')
        self.bank_model=SaralBankPreview(ROOT/row['path'])
        b=self.bank_model.banks
        reach=max(float(np.max(b[side+'_distance_from_shore_km'][:,-1]+b['width_km']/2)) for side in ['left','right'])
        # Conservative spherical bounding envelope for all saved bank rays.
        delta=reach/self.saral.radius;t=self.saral.transform;line=b['native_yx']
        lat=t[3]+t[5]*line[:,0];maxlat=float(np.max(np.abs(lat)))
        dlat=np.degrees(delta)
        dlon=180. if maxlat+dlat>=90 else np.degrees(np.arcsin(np.sin(delta)/np.cos(np.radians(maxlat))))
        pad=np.array([dlat/abs(t[5]),dlon/abs(t[1])])+2
        self.bank_lo=line.min(axis=0)-pad;self.bank_hi=line.max(axis=0)+pad

    def sample_native(self,y,x):
        y,x=np.broadcast_arrays(np.asarray(y,float),np.asarray(x,float));shape=y.shape;y=y.ravel();x=x.ravel()
        out=super().sample_native(y,x)
        target=np.full(len(y),np.nan);override=np.zeros(len(y),bool)
        sel=np.flatnonzero((out['kind']==0)&(y>=self.bank_lo[0])&(y<=self.bank_hi[0])&(x>=self.bank_lo[1])&(x<=self.bank_hi[1]))
        for start in range(0,len(sel),8192):
            q=sel[start:start+8192];raw=self.bank_model.sample_native(y[q],x[q])
            changed=raw['bank_changed'];v=q[changed]
            # This also clears the old outer-join formula beyond the new bank.
            # It never changes approved water, lake or island values.
            out['minimum_land_m'][v]=raw['minimum_land_m'][changed]
            target[v]=raw['minimum_land_m'][changed];override[v]=True
            out['regional_support_m'][v]=map_coordinates(self.coarse,[(y[v]-self.origin[0])/self.step,(x[v]-self.origin[1])/self.step],order=1,mode='nearest')
        out['bank_target_m']=target;out['bank_override']=override
        return {k:v.reshape(shape) for k,v in out.items()}
