"""Check qualified extensions against the connected, corrected native ocean component."""
from pathlib import Path
import numpy as np
from scipy import ndimage
from cearoi_native_geom_v1 import NativeTransform
from world_model.lp_river_meanders import TRANSFORM
from world_model.safe_io import load_json,file_identity


class MarineGrade:
    def __init__(self, native, store, data, accepted):
        wet=(native[0]==0)&(native[1]==0)
        active=load_json(store/'restart/fjords/s13/network-d120.json')
        for patch in active['native_patch_sources']:
            path=store/patch['source']
            assert file_identity(path)['sha256']==patch['source_sha256']
            with np.load(path) as z:
                y,x=z['origin_yx']
                mask=z['changed']
                h,w=mask.shape
                wet[y:y+h,x:x+w][mask]=z['wet'][mask]
        labels,_=ndimage.label(wet)
        marine=labels[2336,7136]
        assert marine>0
        self.ocean=labels==marine
        self.component_cells=int(self.ocean.sum())
        self.transform=NativeTransform.from_json(data/TRANSFORM)
        self.accepted=accepted
        self.locals={}

    def verify(self, row):
        block=row['source']['block']
        if block not in self.locals:
            a,b,c,d=self.accepted.blocks[tuple(map(int,block.split('/')))]['bbox_yx']
            y=max(0,a-32)
            x=max(0,b-32)
            sea=self.ocean[y:min(c+32,self.ocean.shape[0]),x:min(d+32,self.ocean.shape[1])]
            assert sea.any()
            lat=self.transform.latlon((a+c)*.5,(b+d)*.5)[0]
            pitch=self.transform.step_km(float(lat))
            distance=ndimage.distance_transform_edt(~sea,sampling=pitch)
            self.locals[block]=y,x,distance
        y,x,distance=self.locals[block]
        a,b,c,d=row['owner_box']
        shore=row['source']['shore']
        src=row['source_spec']
        lo,hi=src['tangent_start'],src['tangent_stop']
        line=src['normal_native']
        if shore=='W':
            assert self.ocean[lo:hi,line-1].all()
            grades=np.diff(distance[a-y:c-y,b-1-x:d-x],axis=1)
        elif shore=='N':
            assert self.ocean[line-1,lo:hi].all()
            grades=np.diff(distance[a-1-y:c-y,b-x:d-x],axis=0)
        else:
            assert shore=='S' and self.ocean[line+1,lo:hi].all()
            grades=np.diff(distance[a-y:c+1-y,b-x:d-x][::-1],axis=0)
        assert grades.size and grades.min()>=-1e-9,(row['id'],float(grades.min()))
        return float(grades.min())

