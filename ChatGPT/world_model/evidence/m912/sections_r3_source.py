"""C-019. One stamp 106 mountain comparison. No external installation."""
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
box=[1530,1411,2042,2505]
declared.require_inside('lp',box,root=root)
def read(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def save(name,obj):(out/name).write_text(json.dumps(obj,allow_nan=False,indent=2),encoding='utf8')
def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def checked(path,sha):
    if digest(path)!=sha:raise ValueError(str(path))
    return path

catalog=read(E/'ls45/build_r1/out/CANDIDATE.json')
src=checked(Path('F:/LP-terrain')/catalog['restart'],'80af7f69f9adeab5f65034777f8e193d1d0218a78223dc3946108185d2b799b1')
job=out.parent.name.split('_')[0]

with np.load(src) as f:
    p=f['coords'].astype(int)
    z=f['height']
    codes=f['codes']
    wet=f['wet']
    stamp=f['source_stamp']
    signed=f['signed']
    lat,lon,south,east=map(float,f['transform'])
_,h,w=z.shape
ns=10512070.*np.radians(-south/h)
ew=10512070.*np.radians(east/w)*np.cos(np.radians(lat+p[:,0]*south))
cuts=checked(Path('F:/LP-terrain')/catalog['drainage'],'cd680ddb648a3981144a942b5c9eac289390a1d9a3dd460838fee466b5fc8d69')
with np.load(cuts) as f:
    pts=f['native_yx'].astype(int)
    rc=f['fine_rc'].astype(int)
lookup={tuple(q):i for i,q in enumerate(p)}
core=tuple(catalog['peak_index'])
pins=np.zeros_like(wet)
pins[[lookup[tuple(q)] for q in pts],rc[:,0],rc[:,1]]=True
pins[core]=True
moves=np.array([(0,0),(-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1)])
def trace(start):
    k,r,c=map(int,start)
    seq=[]
    while not wet[k,r,c]:
        seq.append((k,r,c))
        a,b=moves[codes[k,r,c]]
        dr,r=divmod(r+a,h)
        dc,c=divmod(c+b,w)
        k=lookup[tuple(p[k]+[dr,dc])]
    return np.array(seq+[(k,r,c)])
signed_ids=np.flatnonzero(signed)
traces=[trace(core),trace((signed_ids[len(signed_ids)//2],h//2,w//2))]
if job=='survey':
    from scipy.ndimage import maximum_filter,minimum_filter
    from PIL import Image
    q=p[stamp]
    lo=q.min(0)
    hi=q.max(0)
    raster=np.full(tuple((hi-lo+1)*[h,w]),np.nan)
    pin=np.zeros_like(raster,bool)
    for k in np.flatnonzero(stamp):
        y,x=(p[k]-lo)*[h,w]
        raster[y:y+h,x:x+w]=z[k]
        pin[y:y+h,x:x+w]=pins[k]
    a=np.nan_to_num(raster)
    rgb=np.repeat((a[:,:,None]/15).astype('u1'),3,axis=2)
    rgb[pin]=[255,0,0]
    Image.fromarray(rgb).resize((600,600)).save(out/'MAP.png')
    stats={}
    with np.load(checked(E/'m712/replay_r1/out/STAGES.npz','6268354cd0a89c67f6110110e5401c18aa3c25d5909a2dd21dad0d7ce2d2872f')) as f:
        for key in ('raw','preferred','retained'):
            v=f[key]
            sl=np.degrees(np.arctan(np.hypot(*np.gradient(v,ns,ew[core[0]]))))
            stats[key]=dict(slope=np.percentile(sl,[50,90,99]).tolist(),relief=[float(np.median(maximum_filter(v,i)-minimum_filter(v,i))) for i in [21,109,217]],flat=float((sl<3).mean()))
        stats['fill']=int((f['retained']-f['preferred']>1).sum())
    save('SURVEY.json',dict(lo=lo.tolist(),hi=hi.tolist(),shape=list(a.shape),fixed=int(pin.sum()),low=float(np.nanmin(raster)),high=float(a.max()),stats=stats))
if job=='gis':
    from reference import reference
    reference(out,save,digest,ns,ew[core[0]])
if job=='build':
    from form106 import build
    build(globals())
if job in ('plate','verify','inspect'):
    version=out.parent.name.split('_')[1]
    surface=D/('build_'+version)/'out/SURFACE.npz'
    if job=='plate':
        from show106 import draw
        draw(globals(),surface)
    else:
        from check106 import check
        check(globals(),surface,version)
if job=='extra':
    from extra106 import review
    version=out.parent.name.split('_')[1]
    review(globals(),D/('build_'+version)/'out/SURFACE.npz')
if job=='sections':
    from transects import compare
    compare(globals())
