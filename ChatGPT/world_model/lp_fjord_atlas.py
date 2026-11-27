"""Portable sparse 50 m fjord tiles. Members are standard, independently readable NumPy arrays."""
from io import BytesIO
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json
import numpy as np
from .lp_fjord_terrain import BLOCK,GROUP,inverse
from .safe_io import load_json
ROLES={1:'new physical bed and water',2:'existing signed freshwater footprint',3:'revised R13 mouth or offshore bed and drawn banks',4:'unequal water levels on previously dry land',5:'receiving marine surface incompatible with candidate',6:'three or more candidate levels'}
def save_array(archive,name,value):
    buf=BytesIO()
    np.save(buf,np.ascontiguousarray(value),allow_pickle=False)
    info=ZipInfo(name+'.npy')
    info.compress_type=ZIP_DEFLATED
    archive.writestr(info,buf.getbuffer(),compresslevel=1)
def read_array(archive,name):
    return np.load(BytesIO(archive.read(name+'.npy')),allow_pickle=False)
def tile_arrays(archive,y,x):
    tag=f'{y}_{x}/'
    role=read_array(archive,tag+'role')
    active=role==1
    bed=np.full(role.shape,np.nan,dtype=np.float32)
    owner=np.full(role.shape,-1,dtype=np.int32)
    bed[active]=read_array(archive,tag+'bed_m')
    owner[active]=read_array(archive,tag+'feature')
    return role,bed,owner
class Hydrography:
    def __init__(self,store,cls,lake,tf,boxes):
        self.cls=cls;self.lake=lake
        self.y0,self.x0=tf.latlon(0,0)
        ya,_=tf.latlon(1,0);_,xa=tf.latlon(0,1)
        self.dy=ya-self.y0;self.dx=xa-self.x0;self.r13=[]
        self.boxes=[b['native_bbox'] for b in boxes]
        for i in (1,2):
            metadata=load_json(store/f'restart/fjords/r13-{i}/revised-grid.json')
            charts=[]
            for k in ('mouth','shelf'):
                with np.load(store/metadata['products'][k]) as z:
                    charts.append((z['along_m'],z['across_m'],z['has_valley_bed']))
            with np.load(store/metadata['products']['native']) as z:
                patch=z['wet'];y,x=z['origin_yx']
                area=self.cls[y:y+patch.shape[0],x:x+patch.shape[1]]
                area[patch]=0
                area[(~patch)&(area<=1)]=4
            self.r13.append((np.array(metadata['face_native_yx']),np.array(metadata['native_to_along_across_m']),metadata['circled_region_native_yxyx'],charts))
    def roles(self,by,bx,bed,win,other,alt,stages):
        iy,ix=np.where(win>=0)
        lat,lon=inverse(iy+by*BLOCK+.5,ix+bx*BLOCK+.5)
        y=(lat-self.y0)/self.dy;x=(lon-self.x0)/self.dx
        ny=np.floor(y+.5).astype(int);nx=np.floor(x+.5).astype(int)
        if np.any((ny<0)|(nx<0)|(ny>=self.cls.shape[0])|(nx>=self.cls.shape[1])):raise ValueError('Outside native LP')
        c=self.cls[ny,nx];fresh=(self.lake[ny,nx]>0)|(c==2)|(c==3)
        sea=c<=1
        for box in self.boxes:
            sea|=(y>=box['y0'])&(y<=box['y1'])&(x>=box['x0'])&(x<=box['x1'])
        protect=np.zeros(len(y),bool)
        for face,matrix,box,charts in self.r13:
            # Respect the corrected shore on the whole circled cut. A narrow offshore
            # footprint continues beyond it and retains the independently surveyed sill.
            protect|=(y>=box[0])&(y<=box[2])&(x>=box[1])&(x<=box[3])
            near=(np.abs(y-face[0])<200)&(np.abs(x-face[1])<250)
            if not near.any():continue
            items=np.flatnonzero(near)
            delta=np.column_stack((y[near]-face[0],x[near]-face[1]))
            s,t=(delta@matrix).T
            for along,across,mask in charts:
                j=np.floor((s-along[0])/(along[1]-along[0])+.5).astype(int)
                i=np.floor((t-across[0])/(across[1]-across[0])+.5).astype(int)
                ok=(j>=0)&(i>=0)&(j<len(along))&(i<len(across))
                protect[items[ok]]|=mask[i[ok],j[ok]]
        feature=win[iy,ix].copy();compete=other[iy,ix];z=bed[iy,ix].copy()
        st=stages[feature]
        valid=compete>=0
        marine_alt=valid&(stages[np.maximum(0,compete)]==0)&sea&(st!=0)
        z[marine_alt]=alt[iy[marine_alt],ix[marine_alt]]
        feature[marine_alt]=compete[marine_alt]
        role=np.ones(len(iy),np.uint8)
        role[valid&~sea]=4
        role[sea&(stages[feature]!=0)]=5
        role[compete==-2]=6
        role[fresh]=2
        role[protect]=3
        active=role==1
        # Quantisation can round a very shallow shore sample to its freshwater datum.
        cap=stages[feature[active]].astype(np.float32)
        z[active]=np.minimum(z[active],np.nextafter(cap,np.float32(-np.inf)))
        values=np.zeros(win.shape,np.uint8)
        values[iy,ix]=role
        return values,feature[active],z[active],(iy,ix,role,feature,compete)
