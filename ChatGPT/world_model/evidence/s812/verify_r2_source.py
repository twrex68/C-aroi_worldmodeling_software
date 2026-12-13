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
xy=guide['axis_projected_xy']
arc=guide['geodesic_station_m']
face=np.array(south['face_native_yx'])
geo=np.array(tf.latlon(*face))
ll=np.array([np.array(tf.latlon(*(face+q)))-geo for q in np.eye(2)])
def native(xy):
    lat,lon=inverse(xy[...,0],xy[...,1])
    return np.floor((np.stack((lat,lon),-1)-geo)@np.linalg.inv(ll)+face+.5).astype(int)
def water(points):
    y,x=native(points).transpose(-1,*range(points.ndim-1))
    ok=(y>=0)&(y<sea.shape[0])&(x>=0)&(x<sea.shape[1])
    return ok&sea[y.clip(0,sea.shape[0]-1),x.clip(0,sea.shape[1]-1)]
with rasterio.open(grid) as ds:
    bands=ds.read().astype(float)
    tr=ds.transform
    nodata=ds.nodata
def sample(points):
    y=np.floor((tr.f-points[...,1])/250).astype(int)
    x=np.floor((points[...,0]-tr.c)/250).astype(int)
    ok=(x>=0)&(x<bands.shape[2])&(y>=0)&(y<bands.shape[1])
    return np.where(ok,bands[:,y.clip(0,bands.shape[1]-1),x.clip(0,bands.shape[2]-1)],nodata)
t=xy[-1]-xy[-2]
t=t/np.linalg.norm(t)
n=np.array([-t[1],t[0]])
if job=='survey':
    result={}
    for angle in range(-90,91,15):
        a=np.deg2rad(angle)
        f=t*np.cos(a)+n*np.sin(a)
        points=xy[-1]+np.arange(501)[None,:,None]*1000*f+np.arange(-32,33)[:,None,None]*1000*[-f[1],f[0]]
        result[str(angle)]=int(np.flatnonzero(np.r_[~water(points).all(0),True])[0])
    axis=sample(xy)[0]
    save('SURVEY.json',dict(t=t.tolist(),native=native(xy[-1]).tolist(),origin=xy[-1].tolist(),clear=result,nodata=nodata,
        gaps=np.flatnonzero(axis==nodata).tolist()[:50],last=axis[-7:].tolist(),start=axis[:8].tolist()))
if job=='build':
    from construct import construct
    construct(xy,arc,guide,t,n,tr,bands,nodata,sample,water,out,save)
if job in ('pack','verify','plate','test'):
    def get(part):
        with np.load(D/'build_r1/out'/(part+'.npz')) as f:return dict(f)
    apron=get('APRON')
    basin=get('BASIN')
    bank=get('SHELF')
    sources={}
    for i,m in enumerate([north,south],1):
        for tag in ('mouth','shelf'):
            sources[str(i)+tag]=load(m['products'][tag])
    sources['fade']=load('terrain/fjords/r13-1/northern-shelf-blend-250m.npz')
    sources.update(apron=apron,basin=basin,bank=bank,guide=guide)
    surface=D/'pack_r1/out/SURFACE.npz'
    if job=='pack':
        r,c=np.nonzero(bands[0]!=nodata)
        bundle={tag+'_'+key:v for tag,data in sources.items() for key,v in data.items()}
        profile=sample(xy)
        profile[:,0]=[-194.,0.,np.nan]
        assert np.all(profile[0,1:]!=nodata)
        np.savez_compressed(out/'SURFACE.npz',**bundle,outer_rows=r.astype('i4'),outer_cols=c.astype('i4'),
            outer_fields=bands[:,r,c],outer_transform=np.array(tr),axis_values=profile,
            ll=ll,geo=geo,face=face,inner_matrices=np.array([m['native_to_along_across_m'] for m in [north,south]]),
            inner_origins=np.array([m['face_native_yx'] for m in [north,south]]))
        save('INDEX.json',dict(surface=digest(out/'SURFACE.npz'),sources=files,partition=digest(root/NATIVE),
             transform=digest(root/TRANSFORM),projection='ra30/shelf.py project and inverse, radius 10512070 m',
             joins=['50 m mouth and 250 m inner shelf, exact coincident samples',
               '49 southeastern signed samples at 24 km, projected axis starts on existing face',
               '250 m outer grid to tangent apron, inherited nearest centres',
               '250 m to 1 km at 32 through 40 km from outer chart end'],
             limitations='Diagnostic marine bed. No final polygon, inland catchment, calibrated abyssal depth or production replacement.'))
    elif job=='plate':
        from plate import draw
        draw(surface,out,save,digest,water)
    else:
        from verify import audit
        audit(globals())


