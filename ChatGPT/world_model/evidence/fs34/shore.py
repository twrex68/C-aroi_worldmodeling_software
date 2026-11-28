"""Evaluate the actual redrawn R13 shoreline on the northern LP 50 m grid."""
import importlib.util
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from build import HERE,PITCH,STORE
from chart import inverse
from world_model.safe_io import file_identity,load_json

class RevisedShore:
    def __init__(self,geo):
        p=HERE.parent/'of28/build.py'
        spec=importlib.util.spec_from_file_location('revised_fjord_geometry',p)
        self.source=importlib.util.module_from_spec(spec);spec.loader.exec_module(self.source)
        s=self.source
        reg=load_json(s.FR/'locate_r1/out/REGISTRATION.json')
        projected=s.FR/'REVISED.png';assert file_identity(projected)['sha256']==reg['revised']['sha256']
        self.image=s.signed(s.water_image(projected)[0]);self.reg=reg['revised'];self.geo=geo;self.metadata=[];self.arrays=[]
        for n in (1,2):
            meta=load_json(STORE/f'restart/fjords/r13-{n}/revised-grid.json')
            assert meta['shore_source_sha256']==reg['revised']['sha256']
            y0,x0=np.floor(np.array(meta['face_native_yx'])-[130,200]).astype(int)
            self.metadata.append(meta);self.arrays.append((y0,x0,s.signed(geo.cls[y0:y0+261,x0:x0+401]<=1)))
    def classify(self,aff,shape):
        rr,cc=np.indices(shape)
        yy=aff.f-50*(rr+.5);xx=aff.c+50*(cc+.5)
        la,lo=inverse(-yy/50.,xx/50.);ny=(la-self.geo.origin[0])/self.geo.step[0];nx=(lo-self.geo.origin[1])/self.geo.step[1]
        coverage=np.zeros(shape,bool);marine=np.zeros(shape,bool);weight=np.zeros(shape)
        for meta,local in zip(self.metadata,self.arrays):
            b=meta['circled_region_native_yxyx'];y0,x0,y1,x1=b
            dist=np.maximum.reduce((y0-ny,ny-y1,x0-nx,nx-x1,np.zeros_like(ny)))
            use=dist<8.
            if not use.any():continue
            mapped=self.source.coastline(ny,nx,self.geo.cls,local,self.image,self.reg,b)
            marine[use]=mapped[use];coverage|=use;weight=np.maximum(weight,np.clip(1.-dist/8.,0,1))
        return coverage,marine,weight
