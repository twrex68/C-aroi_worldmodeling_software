"""Candidate widths/depths with the accepted bank shapes carried from shore.

This reader is for review/proof only. It does not claim acceptance of new wet
sections or completed source-land/mouth/tributary composition.
"""
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity
from saral_bank_preview_v2 import SaralBankPreview


class SaralWidthRevision(SaralBankPreview):
    def __init__(self,control):
        revision=load_json(control)
        for row in revision['inputs'].values():
            if file_identity(ROOT/row['path'])['sha256']!=row['sha256']:raise ValueError('Revision input changed')
        approval=load_json(ROOT/revision['inputs']['bank_approval']['path'])
        if not approval['approved']:raise ValueError('Basis bank approval required')
        row=approval['control']
        if file_identity(ROOT/row['path'])['sha256']!=row['sha256']:raise ValueError('Basis bank control changed')
        super().__init__(ROOT/row['path'])
        row=revision['payload']
        if file_identity(ROOT/row['path'])['sha256']!=row['sha256']:raise ValueError('Revision payload changed')
        with np.load(ROOT/row['path'],allow_pickle=False) as f:values={k:f[k] for k in f.files}
        for key in ['native_yx','chainage_km','water_m']:
            if not np.array_equal(values[key],self.data[key]):raise ValueError('Accepted course or water levels changed')
        self.data.update(values)
        for key in ['width_km','depth_m','bed_m']:self.banks[key]=values[key]
        self.revision=revision

    def sample_xyz(self,points):
        out=super().sample_xyz(points);i=out['segment'];f=out['fraction']
        mean=self.data['mean_depth_m'][i]*(1-f)+self.data['mean_depth_m'][i+1]*f
        depth=out['centre_depth_m'];half=out['width_km']/2;flat=self.revision['central_flat_halfwidth_fraction']
        exponent=(1-flat)/(mean/depth-flat)-1
        r=np.clip(out['distance_km']/half,0,1)
        factor=np.where(r<=flat,1.,np.maximum((1-r)/(1-flat),0)**exponent)
        out['bed_m']=np.where(out['kind']==1,out['centre_water_m']-depth*factor,np.nan)
        out['mean_depth_m']=mean;out['section_area_m2']=out['width_km']*1000*mean
        out['flank_exponent']=exponent
        return out
