"""C-015. One LP join candidate on the P12 path. No external installation."""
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
box=[3248,6107,3504,6429]
declared.require_inside('lp',box,root=root)
def read(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def save(name,obj):(out/name).write_text(json.dumps(obj,allow_nan=False,indent=2),encoding='utf8')
def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def checked(path,sha):
    if digest(path)!=sha:raise ValueError(str(path))
    return path
def primary(src):return checked(root/src['path'],src['sha256'])
controls=read(checked(E/'t002r06/TILE_INPUT.json','274d0010444ade847b42244fe92d13eff8206889311f61281270f366e95540dd'))
district=read(checked(E/'t00205/INDEX.json','00d309a4e2f00e8a0b6e69ac6ca9e112645d4487d4bd636da5747aab91bcc734'))['district_inputs']
src={}
for case in controls['cases']:
    if not case['folder'].startswith('p12_'):continue
    assert case['bbox']==box
    base=E/'tt27/build_r1/out'/case['folder']/'journal'
    doc=read(checked(base/'commit-000001.json',case['commit_sha256']))
    with np.load(checked(base/doc['blob']['path'],case['blob_sha256'])) as f:
        src[case['span_km']]=dict(f)
a=src[30]
for field in ('raw_route_yx','drainage_elevation_m','chainage_m','first_trunk_station'):
    np.testing.assert_array_equal(a[field],src[80][field])
route=a['raw_route_yx'].astype(int)
chain=a['chainage_m']
native=a['drainage_elevation_m']
start=np.array(box[:2])
points=np.argwhere(np.isfinite(native))+start
assert len(points)==860 and tuple(route[0])==(3369,6223) and tuple(route[-1])==(3344,6332)
grade=native[tuple((route-start).T)]
assert grade[-1]==0 and np.all(np.diff(grade)<0)
catalog=read(primary(district['districts_json']))
size=catalog['block_px']
with np.load(primary(district['districts_npz'])) as f:blocks=f['instance']
with np.load(primary(controls['sources']['partition'])) as f:
    cls=f['cls'][box[0]:box[2],box[1]:box[3]]
from cearoi_native_geom_v1 import NativeTransform
tr=NativeTransform.from_json(primary(doc['state']['sources']['transform']))
lat,lon=tr.latlon(3359.5,6221)
lat2,lon2=tr.latlon(3360.5,6222)
my=(lat-lat2)*183470.2327001203
mx=(lon2-lon)*183470.2327001203*np.cos(np.deg2rad(lat))
def owner(q):return blocks[tuple((q//size).T)]
districts=owner(points).copy()
districts[cls[tuple((points-start).T)]==0]=0
assert sorted(np.unique(districts,return_counts=True)[1].tolist())==[1,66,793]
cross=int(np.flatnonzero((route==[3360,6221]).all(axis=1))[0])
assert tuple(route[cross+1])==(3359,6221)
save('INPUT.json',dict(n=len(route),length=float(chain[-1]),source=float(grade[0]),mx=mx,my=my,
   cross=cross,route=route.tolist(),names={str(k):catalog['instances'][k-1]['district_instance_id'] for k in np.unique(districts) if k},
   fields=list(a),grade=grade.tolist(),box=box))
if out.parent.name.startswith('build'):
    from valley import build
    build(a,points,route,chain,grade,start,mx,my,blocks,size,out,save)
job=out.parent.name.split('_')[0]
if job in ('prefix','resume','verify','plate','test'):
    saved=checked(D/'build_r3/out/SURFACE.npz','14fe9e7ed832ec24b55db64f2899b898ec804b9467f9a1c43f8a851cd6f93fdb')
    with np.load(saved) as f:data=dict(f)
if job in ('prefix','resume'):
    from dispatch import dispatch
    dispatch(data,src,start,mx,my,out.parent,save,read,digest)
if job in ('test','verify'):
    from readback import audit
    report=audit(data,a,points,route,chain,grade,start,mx,my,blocks,size,read,D,save)


if job=='resume':
    from contact import diagnose
    diagnose(data,save)


if job=='prefix':
    from render import render
    idx=np.searchsorted(data['ids'],np.ravel_multi_index(data['axis'].T,data['shape']))
    metrics={}
    for phase,g,s in [('initial','initial','initial_stage'),('final','ground','water')]:
        metrics[phase]=dict(wet=int(np.isfinite(data[s]).sum()),axis_depth_max=float(np.max(data[s][idx]-data[g][idx])))
    render(data,D,out,checked,metrics,save,digest)
if job=='verify':
    from issue import issue
    issue(report,D,data,read,save,digest,saved,D/'prefix_r3/out')
