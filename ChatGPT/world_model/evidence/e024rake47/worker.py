"""C-047. Transfer test on LP-E024."""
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
box=[4048,3744,4113,3764]
declared.require_inside('lp',box,root=root)
def read(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def save(name,obj):(out/name).write_text(json.dumps(obj,allow_nan=False,indent=2),encoding='utf8')
def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def checked(path,sha):
    if digest(path)!=sha:raise ValueError(str(path))
    return path
def primary(src):return checked(root/src['path'],src['sha256'])
from survey import survey
from scipy.ndimage import distance_transform_edt
base=root/'ChatGPT/world_model/evidence'
meta=read(E/'jn21/candidate_r1/out/GENERATION.json')
z=np.load(checked(base/'jn21/candidate_r1/out/PLAIN.npy',meta['plain_sha256']))
with np.load(checked(base/'rc21/chart_r2/out/CHART.npz',read(E/'rc21/chart_r2/out/CHART.json')['chart_sha256'])) as f:
    assert np.all(f['owner'][:,390:]==24)
    fixed=f['fixed'][:,390:].copy()
with np.load(root/'v3_new_world/modeling/intermediates/rf1/ranges_20260918_v3/lp_ranges.npz') as f:
    ranges=f['range_id'][4048:4113,3744:3764]
y,x=np.indices(z.shape)
barred=np.isin(ranges[y//45,x//39],[4,5])
free=~(fixed|barred)

job=out.parent.name.split('_')[0]
doc=read(checked(E/'ms27/network_r2/out/MEGA_RIVERS.json','5f0bdfbcc3e7d423b900fbdca198a6c1cb2e47a7d372e0300b8fc72f2949fcf5'))
reg=read(checked(E/'ms27/register_r3/out/REGISTRATION.json','f7642bd07413b5564ab6e660a621b471416f9fbe9a38e85e3cf9d2c91e215f34'))
margin=reg['sheets']['lp']['locator_margin_native_px']
native=np.moveaxis(np.indices(ranges.shape),0,-1)+[4048,3744]
near=np.full(ranges.shape,np.inf)
for edge in doc['edges']:
    pts=np.array(edge['native_yx'])
    for a,b in zip(pts,pts[1:]):
        if (np.maximum(a,b)<[4000,3695]).any() or (np.minimum(a,b)>[4160,3810]).any():continue
        t=np.clip(((native-a)*(b-a)).sum(axis=2)/max(1.e-8,np.sum((b-a)**2)),0,1)
        near=np.minimum(near,np.hypot(native[:,:,0]-a[0]-t*(b-a)[0],native[:,:,1]-a[1]-t*(b-a)[1]))

# One native pixel extra around the registration margin covers every
# subcell of the native footprint and rounding to its centre.
free &= (near[y//45,x//39] > margin+1)
save('CONTROL_DISTANCE.json',dict(margin=margin,minimum_allowed=float(near[y//45,x//39][free].min())))
distance=distance_transform_edt(free)
if job=='oblique':
    from oblique import measure
    measure(D,read,digest,save)
    sys.exit(0)
if job=='audit':
    from rib_check import locations
    with np.load(checked(E/'e024core46/build_r3/out/SURFACE.npz','5430b737086b2e290913f749328ef2b2292200bd76c5ea42e1e84ac67f4ee1d9')) as f:
        save('AUDIT.json',{k:locations({i[len(k)+1:]:f[i] for i in f if i.startswith(k+'_')}) for k in ('rolling','level')})
    sys.exit(0)
from transfer import run
run(z,free,distance,job,D,out,save,read,digest)
