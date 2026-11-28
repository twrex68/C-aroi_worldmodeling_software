"""Apply the author-retained native fjord district to general upland ground."""
from pathlib import Path
import numpy as np
from build import Geography,NO
from chart import inverse
from world_model.lp_terrain_bindings import checked_sha

DISTRICT='v3_new_world/modeling/intermediates/rf1/fjord_districts_20261002_v1/fjord_districts.npz'
DIGEST='8e5e2e3a5721a8027445e8001c1f74bd37f4af9b7bf14a46a55d5e0e7da91736'

class District:
    def __init__(self,root,tf,native,lakes):
        checked_sha(root/DISTRICT,DIGEST)
        with np.load(root/DISTRICT) as data:self.district=data['lp']
        self.native=native;self.lakes=lakes
        self.origin=np.array(tf.latlon(0,0))
        self.step=np.array(tf.latlon(1,1))-self.origin
    def flags(self,x,y):
        lat,lon=inverse(-y/50.,x/50.)
        iy=np.clip(np.floor((lat-self.origin[0])/self.step[0]+.5).astype(int),0,self.native.shape[0]-1)
        ix=np.clip(np.floor((lon-self.origin[1])/self.step[1]+.5).astype(int),0,self.native.shape[1]-1)
        land=(self.native[iy,ix]>=4)&(self.lakes[iy,ix]==0)
        return land,self.district[iy,ix]!=0
    def window(self,aff,shape):
        rr,cc=np.indices(shape)
        return self.flags(aff.c+50.*(cc+.5),aff.f-50.*(rr+.5))

class FineGeography(Geography):
    def __init__(self,root,profiles):
        super().__init__(root,profiles)
        self.d110=District(root,self.tf,self.cls,self.lake)

def constrain(data,prior,approved,outside,metrics,masks):
    old=prior[0]!=NO;ref=approved[0]!=NO
    restore=outside & ~ref
    data[:,restore]=prior[:,restore]
    masks['ordinary_released'][outside]=False
    masks['fixed'][:]=old & ~ref & ~masks['ordinary_released']
    if 'new_coastal_face' in masks:
        masks['new_coastal_face'][outside]=False
        metrics['new_coastal_face_cells']=int(masks['new_coastal_face'].sum())
    wet=data[1]!=NO;dry=(data[0]!=NO)&~wet;new=~old&~ref
    allowed=masks['ordinary_released']
    metrics.update(dry_added=int((dry&new).sum()),wet_added=int((wet&new).sum()),
        active_cells=int((data[0]!=NO).sum()),remaining_unbuilt=int((data[0]==NO).sum()),
        regraded_bed=int((allowed&wet&(data[0]!=prior[0])).sum()),
        former_wet_now_dry=int((allowed&dry).sum()),fixed_previous=int(masks['fixed'].sum()),
        d110_reviewed=DIGEST)
