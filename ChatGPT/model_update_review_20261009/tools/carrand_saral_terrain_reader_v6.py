"""Compose the amended main widths/depths with accepted lakes and bank shapes."""
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json
from carrand_saral_terrain_reader_v5 import SaralSystemTerrain as PriorTerrain
from saral_width_revision_reader_v1 import SaralWidthRevision


class SaralSystemTerrain(PriorTerrain):
    def __init__(self,manifest):
        super().__init__(manifest)
        approval=load_json(ROOT/self.record['inputs']['width_approval']['path'])
        if not approval['approved']:raise ValueError('Width/depth amendment continuation required')
        if approval['amended_control']!=self.record['inputs']['width_revision']:raise ValueError('Amendment identity mismatch')
        self.saral=SaralWidthRevision(ROOT/self.record['inputs']['width_revision']['path'])
        self.bank_model=self.saral
        b=self.bank_model.banks
        reach=max(float(np.max(b[side+'_distance_from_shore_km'][:,-1]+b['width_km']/2)) for side in ['left','right'])
        delta=reach/self.saral.radius;t=self.saral.transform;line=b['native_yx'];lat=t[3]+t[5]*line[:,0];maxlat=float(np.max(np.abs(lat)))
        dlat=np.degrees(delta);dlon=180. if maxlat+dlat>=90 else np.degrees(np.arcsin(np.sin(delta)/np.cos(np.radians(maxlat))))
        pad=np.array([dlat/abs(t[5]),dlon/abs(t[1])])+2
        self.bank_lo=line.min(axis=0)-pad;self.bank_hi=line.max(axis=0)+pad
