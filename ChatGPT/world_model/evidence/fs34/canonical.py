"""Install the 56 measured canonical F4 receivers into the original global-slot profile arrays."""
import numpy as np
from sites import STORE,signed_profiles
from world_model.safe_io import file_identity,load_json

def canonical_profiles():
    p=signed_profiles()
    path='drainage/fjords/s13/f4-f5-canonical-profiles-v1.npz'
    manifest=load_json(STORE/'releases/lp-fjord-f4-f5-canonical-profiles-v1.json')
    assert file_identity(STORE/path)==manifest['files'][path]
    with np.load(STORE/path) as c:
        slots=c['feature_index'];omit=c['omit_slots']
        assert len(slots)==56 and len(omit)==109 and not np.intersect1d(slots,omit).size
        np.testing.assert_array_equal(c['feature_id'],p['feature_id'][slots])
        offsets=p['feature_offsets'];length=np.diff(offsets);length[slots]=np.diff(c['feature_offsets'])
        updated=np.r_[0,np.cumsum(length)].astype(offsets.dtype)
        owners=np.repeat(np.arange(len(length),dtype='int32'),length)
        index=offsets[owners]+np.arange(len(owners),dtype='int32')-updated[owners]
        np.clip(index,0,offsets[-1]-1,out=index)
        for name in ('native_yx','chainage_m','width_m','floor_m'):
            v=p[name][index]
            for j,slot in enumerate(slots):
                lo,hi=c['feature_offsets'][j:j+2];v[updated[slot]:updated[slot+1]]=c[name][lo:hi]
            p[name]=v
        p['feature_offsets']=updated
        for name in ('root_index','parent_index','parent_station_m','plate','stage_m'):
            value=p[name].copy();value[slots]=c[name];p[name]=value
        for slot in slots:
            j=p['parent_index'][slot];pos=p['parent_station_m'][slot]
            lo,hi=updated[j:j+2]
            z=np.interp(pos,p['chainage_m'][lo:hi],p['floor_m'][lo:hi])
            assert abs(float(p['floor_m'][updated[slot]])-z)<1.e-4
    return p,set(map(int,omit)),manifest['files'][path]
