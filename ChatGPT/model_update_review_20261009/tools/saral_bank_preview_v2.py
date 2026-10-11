"""Continuous approved bank controls; exact outer-edge snap, not terrain adoption."""
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity
from saral_continuous_terrain_v2 import SaralMainTerrain


class SaralBankPreview(SaralMainTerrain):
    def __init__(self, control):
        self.bank_record=load_json(control)
        for row in self.bank_record['inputs'].values():
            if file_identity(ROOT/row['path'])['sha256']!=row['sha256']:raise ValueError('Bank proposal input changed')
        super().__init__(ROOT/self.bank_record['inputs']['main_approval']['path'])
        row=self.bank_record['payload']
        if file_identity(ROOT/row['path'])['sha256']!=row['sha256']:raise ValueError('Bank proposal payload changed')
        with np.load(ROOT/row['path'],allow_pickle=False) as f:self.banks={key:f[key] for key in f.files}
        for key in ['native_yx','chainage_km','water_m','bed_m','depth_m','width_km']:
            if not np.array_equal(self.banks[key],self.data[key]):raise ValueError('Wet geometry changed')

    def sample_xyz(self,points):
        out=super().sample_xyz(points);shape=out['kind'].shape
        i=out['segment'].ravel();f=out['fraction'].ravel();left=out['signed_distance_km'].ravel()>=0
        def value(key):
            a=self.banks[key]
            ff=f[:,None] if a.ndim==2 else f
            return a[i]*(1-ff)+a[i+1]*ff
        x=np.where(left[:,None],value('left_distance_from_shore_km'),value('right_distance_from_shore_km'))
        z=np.where(left[:,None],value('left_height_above_water_m'),value('right_height_above_water_m'))
        half=out['width_km'].ravel()/2;r=out['distance_km'].ravel()
        r=np.where(abs(r-half)<=1e-9,half,r);u=r-half
        # Match the shore convention at the outer support edge: a native/XYZ
        # roundtrip must not drop an endpoint for sub-micrometre roundoff.
        u=np.where(abs(u-x[:,-1])<=1e-9,x[:,-1],u)
        changed=np.maximum.reduce([np.where(left,value('left_open_weight'),value('right_open_weight')),value('shallow_weight'),value('steep_weight')])>0
        bank=changed&(u>=0)&(u<=x[:,-1])
        h=z[:,1]*np.clip(u/x[:,1],0,1)
        h=np.where(u>x[:,1],z[:,1]+(z[:,2]-z[:,1])*np.clip((u-x[:,1])/(x[:,2]-x[:,1]),0,1),h)
        q=np.clip((u-x[:,2])/(x[:,3]-x[:,2]),0,1)
        h=np.where(u>x[:,2],z[:,2]+(z[:,3]-z[:,2])*q*q*(3-2*q),h)
        minimum=out['minimum_land_m'].ravel().copy();kind=out['kind'].ravel().copy()
        # Replace old enclosing-bank controls in modified dry reaches. A max
        # with the old rims would silently restore the wall the author removed.
        dry_changed=changed&(u>=0);minimum[dry_changed]=np.nan;kind[dry_changed]=0
        minimum[bank]=out['centre_water_m'].ravel()[bank]+h[bank];kind[bank]=2
        out['kind']=kind.reshape(shape);out['minimum_land_m']=minimum.reshape(shape)
        out['bank_changed']=changed.reshape(shape)
        out['inner_plain_distance_km']=(half+x[:,2]).reshape(shape)
        out['outer_plain_distance_km']=(half+x[:,3]).reshape(shape)
        return out
