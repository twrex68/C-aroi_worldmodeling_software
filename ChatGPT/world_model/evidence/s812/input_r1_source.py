"""C-018. Two R13 mouths and one provisional basin. No external installation."""
from pathlib import Path
import argparse,hashlib,json,os,sys,traceback
ap=argparse.ArgumentParser()
for key in ('root','work','out'):ap.add_argument('--'+key,type=Path,required=True)
args=ap.parse_args()
out=args.out
out.mkdir()
def failure(kind,value,tb):
    (out/'FAILURE.txt').write_text(''.join(traceback.format_exception(kind,value,tb)),encoding='utf8')
sys.excepthook=failure
import numpy as np
from world_model.obligations import declared
D=Path(__file__).parent
E=D.parent
root=Path(os.environ['CEAROI_ROOT'])
box=[0,0,7572,8192]
declared.require_inside('lp',box,root=root)
def read(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def save(name,obj):(out/name).write_text(json.dumps(obj,allow_nan=False,indent=2),encoding='utf8')
def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def checked(path,sha):
    if digest(path)!=sha:raise ValueError(str(path))
    return path

import rasterio
from cearoi_native_geom_v1 import NativeTransform
from world_model.evidence.ra30.survey import NATIVE,TRANSFORM
from world_model.evidence.ra30.shelf import inverse,project
store=Path('F:/LP-terrain')
tf=NativeTransform.from_json(root/TRANSFORM)
job=out.parent.name.split('_')[0]
files={}
for name in ('revised-shore-and-trough-1','revised-shore-and-trough-2','northern-shelf-blend-v1','southeastern-shelf-edge-v1','b19-shore-flanks-v1'):
    for path,meta in read(store/('releases/r13-'+name+'.json'))['files'].items():
        files[path]=meta['sha256']
def path(key):
    return checked(store/key,files[key])
def load(key):
    with np.load(path(key)) as f:return dict(f)
north,south=[read(path(f'restart/fjords/r13-{i}/revised-grid.json')) for i in (1,2)]
grid=path('terrain/fjords/r13-2/southeastern-trough-and-shelf-edge-250m.tif')
guide=load('drainage/fjords/r13-2/outer-shelf-centreline-and-face.npz')
with np.load(root/NATIVE) as f:
    sea=(f['cls']<=1)&(f['lake_id']==0)
for m in [north,south]:
    a=load(m['products']['native'])
    y,x=a['origin_yx']
    h,w=a['wet'].shape
    sea[y:y+h,x:x+w]=a['wet']
if job=='input':
    info={}
    for key in files:
        if key.endswith('npz'):
            z=load(key)
            info[key]={k:list(v.shape) for k,v in z.items()}
    with rasterio.open(grid) as f:info['grid']=[f.shape,list(f.transform),f.descriptions]
    info['guide_ends']={k:[v[0].tolist(),v[-1].tolist()] for k,v in guide.items() if v.ndim in (1,2) and v.size<=v.shape[0]*2}
    save('SOURCES.json',info)
    save('HASHES.json',files)
