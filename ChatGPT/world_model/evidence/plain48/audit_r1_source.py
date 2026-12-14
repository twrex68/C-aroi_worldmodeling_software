"""C-048 plains transfer."""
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
box=[4896,4800,6432,6144]
declared.require_inside('lp',box,root=root)
def read(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def save(name,obj):(out/name).write_text(json.dumps(obj,allow_nan=False,indent=2),encoding='utf8')
def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def checked(path,sha):
    if digest(path)!=sha:raise ValueError(str(path))
    return path
def primary(src):return checked(root/src['path'],src['sha256'])
src=read(E/'rc21/bind_r1/out/C2.json')['sources']
job=out.parent.name.split('_')[0]
from scipy import ndimage as nd
y0,x0,y1,x1=box
slice0=np.s_[y0:y1,x0:x1]
z=np.load(primary(src['parent']),mmap_mode='r')[slice0].astype(float)
with np.load(primary(src['blocks'])) as f:
    district=f['instance'][y0//96:y1//96,x0//96:x1//96]
with np.load(primary(src['partition'])) as f:
    land=f['cls'][slice0]
catalog=read(primary(read(E/'t00205/INDEX.json')['district_inputs']['districts_json']))
assert catalog['instances'][30]['class_id']=='D09' and catalog['instances'][30]['district_instance_id']=='LP-E031'
with np.load(root/'v3_new_world/modeling/intermediates/rf1/ranges_20260918_v3/lp_ranges.npz') as f:
    ranges=f['range_id'][slice0]
valid=(district.repeat(96,axis=0).repeat(96,axis=1)==31)&(land!=0)&(ranges==0)&(z>0)
doc=read(checked(E/'ms27/network_r2/out/MEGA_RIVERS.json','5f0bdfbcc3e7d423b900fbdca198a6c1cb2e47a7d372e0300b8fc72f2949fcf5'))
for edge in doc['edges']:
    pts=np.array(edge['native_yx'])-[y0,x0]
    for a,b in zip(pts,pts[1:]):
        if (np.maximum(a,b)<-40).any() or (np.minimum(a,b)>np.array(z.shape)+40).any():continue
        for y,x in np.rint(np.linspace(a,b,2+int(np.linalg.norm(b-a)))).astype(int):
            valid[max(0,y-30):max(0,y+31),max(0,x-30):max(0,x+31)]=False
if job=='site':
    from world_model.evidence.e024rake47.survey import drainage,paths
    rec=drainage(z)
    area,_=paths(z,rec,valid)
    area=area.reshape(z.shape)
    options=[]
    for y in range(20,len(z)-20,16):
        for x in range(20,z.shape[1]-20,16):
            window=np.s_[y-18:y+19,x-18:x+19]
            if not valid[window].all():continue
            heights=z[window]
            if not (30<heights.ptp() if hasattr(heights,'ptp') else 30<np.ptp(heights)):continue
            if 40<=area[y,x]<=400 and np.ptp(heights)<250:
                options.append([abs(float(area[y,x])-150),y+y0,x+x0,float(np.ptp(heights)),int(area[y,x])])
    save('SITE.json',dict(count=len(options),valid=int(valid.sum()),sites=sorted(options)[:10],classes=np.unique(land).tolist()))
    sys.exit()
if job=='audit':
    from world_model.evidence.e024rake47.check import route
    from world_model.evidence.e024rake47.trace_network import count
    from measure_runs import report
    with np.load(checked(D/'build_r3/out/REJECTED.npz',read(D/'verify_r1/out/VERIFY.json')['surface_sha256'])) as data:
        report(data,route,count,save)
    sys.exit()
if job=='verify':
    from readback import verify
    verify(D,out,save,read,digest)
    sys.exit()
from build import build
data=build(z,valid,read(D/'site_r1/out/SITE.json')['sites'][0],box,root,save,out)
if job=='build':
    np.savez_compressed(out/'SURFACE.npz',**data)
    save('BUILD.json',dict(surface=digest(out/'SURFACE.npz')))
elif job=='repeat':
    with np.load(D/read(D/'run.json')['build']/'out/SURFACE.npz') as original:
        assert set(original.files)==set(data)
        for k in data:np.testing.assert_array_equal(original[k],data[k])
    save('REPLAY.json',dict(fields=len(data),exact=True))
