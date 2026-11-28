"""Read immutable 50 m numerical ownership underneath the two source tiles at F3."""
from zipfile import ZipFile
import numpy as np
from world_model.safe_io import file_identity,load_json
from io import BytesIO

def read_array(archive,name):
    return np.load(BytesIO(archive.read(name+'.npy')),allow_pickle=False)

def tile_arrays(archive,y,x):
    tag=f'{y}_{x}/'
    kind=read_array(archive,tag+'role');active=kind==1
    z=np.full(kind.shape,np.nan,np.float32);o=np.full(kind.shape,-1,np.int32)
    z[active]=read_array(archive,tag+'bed_m');o[active]=read_array(archive,tag+'feature')
    return kind,z,o

ATLAS='atlas-63dad9d9932539'

def source_cells(store,transform,shape):
    row,col=np.indices(shape)
    gy=row+int(round(-transform.f/50))
    gx=col+int(round(transform.c/50))
    kind=np.zeros(shape,np.uint8);owner=np.full(shape,-1,np.int32);bed=np.full(shape,np.nan,np.float32)
    by,bx=gy//512,gx//512
    tags=[]
    for ry,rx in np.unique(np.column_stack((gy.ravel()//4096,gx.ravel()//4096)),axis=0):
        tag=f'r{"m" if ry<0 else "p"}{abs(ry):03}c{"m" if rx<0 else "p"}{abs(rx):03}'
        name='terrain/fjords/s13/'+ATLAS+'/'+tag+'.npz'
        release=load_json(store/('releases/fjord-'+ATLAS+'-'+tag+'.json'))
        identity=release['files'][name]
        assert file_identity(store/name)==identity
        tags.append(dict(path=name,identity=identity))
        region=(gy//4096==ry)&(gx//4096==rx)
        with ZipFile(store/name) as ar:
            there={tuple(v) for v in read_array(ar,'blocks')}
            for y,x in np.unique(np.column_stack([by[region],bx[region]]),axis=0):
                ly,lx=y%8,x%8
                if (ly,lx) not in there:continue
                active=(by==y)&(bx==x);ij=gy[active]%512,gx[active]%512
                a,b,c=tile_arrays(ar,ly,lx)
                kind[active]=a[ij];owner[active]=c[ij];bed[active]=b[ij]
    return kind,owner,bed,tags
