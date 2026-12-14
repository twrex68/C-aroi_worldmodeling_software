"""C-049 plains transfer."""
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
if job=='packet':
    from PIL import Image
    sys.path.insert(0,str(D.parent.parent/'loop'))
    from review_batch import generate
    from blind_sheet import make
    p=D/'verify_r3/out'
    assert read(p/'VERIFY.json')['passed']
    panels={}
    for key,k in [('parent','prior'),('candidate','wide')]:
        image=Image.new('RGB',(801,1610),'white')
        image.paste(Image.open(p/(k+'.png')))
        image.paste(Image.open(p/(k+'_network.png')),(0,809))
        panels[key]=out/(key+'.png')
        image.save(panels[key])
    for role in ('visual','goal'):
        generate('C-049',role,panels['parent'],panels['candidate'],out/role,out/(role+'.json'))
    make(dict(parent=p/'prior.png',candidate=p/'wide.png'),[D.parent/'p14river39/prefix_r2/out/Rebuilt_NW_Water.png'],(0,0,641,641),out/'visual'/'rank.png',out/'rank.json')
    sys.exit()
if job=='test':
    from world_model.production_research import test_flow_form as flow
    from world_model.production_research import test_tributary_quality as quality
    from world_model.production_research import test_channel_network, test_valley_spacing, test_channel_tangents, test_rolling_divides
    for module in (flow,quality,test_channel_network,test_valley_spacing,test_channel_tangents,test_rolling_divides):
        for k,f in vars(module).items():
            if k.startswith('test_') and callable(f):
                f()
                save(k+'.json',dict(passed=True))
    sys.exit()
if job=='relief':
    measures={}
    for name,source,pad in [('prior',D.parent/'plain48/build_r3/out/REJECTED.npz',0),
                             ('wide',D/'build_r3/out/SURFACE.npz',240)]:
        with np.load(checked(source,read((D if pad else D.parent/'plain48')/('verify_r3' if pad else 'verify_r1')/'out/VERIFY.json')['surface_sha256'])) as f:
            crop=np.s_[pad:pad+801,pad:pad+801]
            h=f['ground'][crop]
            dry=~f['wet'][crop]
        relief=nd.maximum_filter(h,21)-nd.minimum_filter(h,21)
        y,x=np.indices(h.shape)
        interior=(y>=10)&(x>=10)&(y<=790)&(x<=790)&dry
        measures[name]={}
        for region,mask in [('all',interior),('southeast',interior&(y>400)&(x>400))]:
            a=relief[mask]
            measures[name][region]=dict(median_1km_m=float(np.median(a)),below_5m_pct=float(np.mean(a<5)*100))
    save('RELIEF.json',measures)
    sys.exit()
if job=='audit':
    with np.load(D/'build_r2/out/REJECTED.npz') as data:
        report=[]
        for run in read(D/'build_r2/out/HELD.json'):
            a,b=np.array(run['start']),np.array(run['end'])
            rows=a[:,None]+((b-a)//run['steps'])[:,None]*np.arange(run['steps']+1)
            h=data['ground'][tuple(rows)]
            p=data['proposal'][tuple(rows)]
            report.append(dict(location=run,previous=p.tolist(),final=h.tolist(),fall=(-np.diff(h)).tolist()))
    save('PROFILE.json',report)
    sys.exit()
if job=='verify':
    from readback import verify
    verify(D,out,save,read,digest)
    sys.exit()
from build import build
data=build(z,valid,[1,5844,5316,56.49,149],box,root,save,out)
if job=='build':
    np.savez_compressed(out/'SURFACE.npz',**data)
    save('BUILD.json',dict(surface=digest(out/'SURFACE.npz')))
elif job=='repeat':
    with np.load(D/read(D/'run.json')['build']/'out/SURFACE.npz') as original:
        assert set(original.files)==set(data)
        for k in data:np.testing.assert_array_equal(original[k],data[k])
    save('REPLAY.json',dict(fields=len(data),exact=True))
