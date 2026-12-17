"""C-039. One LP join candidate on the P14 path. No external installation."""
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
box=[2989,5997,3361,6520]
declared.require_inside('lp',box,root=root)
def read(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def save(name,obj):(out/name).write_text(json.dumps(obj,allow_nan=False,indent=2),encoding='utf8')
def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def checked(path,sha):
    if digest(path)!=sha:raise ValueError(str(path))
    return path
def primary(src):return checked(root/src['path'],src['sha256'])
job=out.parent.name.split('_')[0]
if job=='trial':
    from world_model.production_research.test_floodplain import test_banks
    test_banks()
    from world_model.production_research.test_floodplain import test_spread
    test_spread()
    from world_model.production_research.test_valley_landscape import test_relief
    test_relief()
    from world_model.production_research.test_alluvial_corridor import test_corridor
    test_corridor()
    from world_model.production_research.test_bank_continuity import test_continuity
    test_continuity()
    from world_model.production_research.test_floodplain_relief import fixtures
    save('TRANSFER.json',list(fixtures()))
    from world_model.production_research.test_river_sections import fixtures as channels
    save('CHANNELS.json',list(channels()))
    save('TEST.json',dict(sides=[201,401],landscape_sides=[151,301],passed=True))
    sys.exit(0)
controls=read(checked(E/'t002r06/TILE_INPUT.json','274d0010444ade847b42244fe92d13eff8206889311f61281270f366e95540dd'))
district=read(checked(E/'t00205/INDEX.json','00d309a4e2f00e8a0b6e69ac6ca9e112645d4487d4bd636da5747aab91bcc734'))['district_inputs']
src={}
for case in controls['cases']:
    if not case['folder'].startswith('p14_'):continue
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
assert len(points)==1917 and tuple(route[0])==(3237,6148) and tuple(route[-1])==(3085,6423)
grade=native[tuple((route-start).T)]
assert grade[-1]==0 and np.all(np.diff(grade)<0)
catalog=read(primary(district['districts_json']))
size=catalog['block_px']
with np.load(primary(district['districts_npz'])) as f:blocks=f['instance']
with np.load(primary(controls['sources']['partition'])) as f:
    cls=f['cls'][box[0]:box[2],box[1]:box[3]]
from cearoi_native_geom_v1 import NativeTransform
tr=NativeTransform.from_json(primary(doc['state']['sources']['transform']))
lat,lon=tr.latlon(3204,6239.5)
lat2,lon2=tr.latlon(3205,6240.5)
my=(lat-lat2)*183470.2327001203
mx=(lon2-lon)*183470.2327001203*np.cos(np.deg2rad(lat))
def owner(q):return blocks[tuple((q//size).T)]
districts=owner(points).copy()
districts[cls[tuple((points-start).T)]==0]=0
assert sorted(np.unique(districts,return_counts=True)[1].tolist())==[1,641,1275]
cross=int(np.flatnonzero((route==[3204,6239]).all(axis=1))[0])
assert tuple(route[cross+1])==(3204,6240)
save('INPUT.json',dict(n=len(route),length=float(chain[-1]),source=float(grade[0]),mx=mx,my=my,
   cross=cross,route=route.tolist(),names={str(k):catalog['instances'][k-1]['district_instance_id'] for k in np.unique(districts) if k},
   fields=list(a),grade=grade.tolist(),box=box))

if job!='survey':assert read(D/'trial_r1/out/TEST.json')['passed']
assert read(E/'p14flow38/verify_r1/out/VERIFY.json')['passed']
parent=checked(E/'p14flow38/build_r1/out/SURFACE.npz','2cc7cc13947dc3836cb26b37587fc4e1bdcb9397e4e491cd277833f806f089c5')
with np.load(parent) as f:old=dict(f)
if job=='survey':
    from metrics import describe
    with np.load(checked(E/'p14flow38/build_r1/out/UNCONSTRAINED.npz',read(E/'p14flow38/build_r1/out/BUILD.json')['proposal'])) as f:
        save('BASE.json',dict(before=describe(old,f['ground']),after=describe(old,old['ground'])))
    sys.exit(0)
if job=='build':
    data=dict(old)
else:
    saved=checked(D/'build_r2/out/SURFACE.npz',read(D/'build_r2/out/BUILD.json')['surface'])
    with np.load(saved) as f:data=dict(f)
if job in ('build','prefix','resume'):
    from dispatch import dispatch
    dispatch(old,data,src,start,mx,my,out.parent,save,read,digest)
if job=='prefix':
    from render import render
    render(old,data,out,save,digest)
if job=='verify':
    from readback import audit
    from issue import issue
    report=audit(data,a,points,route,chain,grade,start,mx,my,blocks,size,read,D,save)
    issue(report,D,data,read,save,digest,saved,D/'prefix_r2/out',old)
if job=='prefix':
    from readback import audit
    audit(data,a,points,route,chain,grade,start,mx,my,blocks,size,read,D,save)
    y,x=np.divmod(data['ids'],data['shape'][1])
    y+=data['lo'][0]
    x+=data['lo'][1]
    delta=data['ground']-old['ground']
    m=(np.maximum(abs(y),abs(x))>320)&(delta!=0)
    save('EXTERIOR.json',dict(count=int(m.sum()),boxes=[
        [int(t[m].min()),int(t[m].max())] for t in (y,x)] if m.any() else [],
         max_m=float(abs(delta[m]).max()) if m.any() else 0.))
