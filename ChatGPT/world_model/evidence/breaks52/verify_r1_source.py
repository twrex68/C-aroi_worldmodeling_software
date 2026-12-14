"""C-052 plains transfer."""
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
job=out.parent.name.split('_')[0]
config=read(D/'run.json')
baseline=checked(E/'sides51/build_r2/out/SURFACE.npz','c7979d0b232aa4bbee028a9c6e7b45307637241af888126647296f05e8cb16b2')
if job=='verify':
    from readback import verify
    verify(D,out,save,read,digest)
    sys.exit()
if job in ('build','repeat'):
    from world_model.production_research.valley_breaks import restore
    with np.load(baseline) as f:data=dict(f)
    seeds=data['wet']|data['edge']
    prior=data['ground']
    data['ground'],info=restore(prior,data['watershed'],seeds,~seeds,float(data['spacing_m']))
    data['proposal']=prior
    if job=='build':
        np.savez_compressed(out/'SURFACE.npz',**data)
        save('BUILD.json',dict(surface=digest(out/'SURFACE.npz'),details=info))
    else:
        with np.load(D/config['build']/'out/SURFACE.npz') as orig:
            assert set(orig.files)==set(data)
            for k in data:np.testing.assert_array_equal(orig[k],data[k])
        save('REPLAY.json',dict(fields=len(data),exact=True))
    sys.exit()
if job=='test':
    from world_model.production_research.test_valley_breaks import test_exclusions,test_recovery
    test_exclusions()
    save('TESTS.json',test_recovery())
if job=='packet':
    sys.path.insert(0,str(D.parent.parent/'loop'))
    from review_batch import generate
    from blind_sheet import make
    p=D/config['verify']/'out'
    assert read(p/'VERIFY.json')['passed']
    for role in ('visual','goal'):
        generate('C-052',role,p/'prior.png',p/'restored.png',out/role,out/(role+'.json'))
    make(dict(parent=p/'prior.png',candidate=p/'restored.png'),[E/'p14river39/prefix_r2/out/Rebuilt_NW_Water.png'],(0,0,641,641),out/'visual'/'rank.png',out/'rank.json')
if job=='tiebreak':
    from sections import continuity
    from analysis_grid import route
    from PIL import Image
    table={}
    for key,src in [('prior',baseline),('restored',checked(D/'build_r2/out/SURFACE.npz',read(D/'build_r2/out/BUILD.json')['surface']))]:
        with np.load(src) as f:
            h=f['ground']
            seeds=f['wet']|f['edge']
            pad=int(f['margin'])
        image=np.asarray(Image.open(D/config['verify']/'out'/(key+'.png')).convert('L'),float)
        assert image.shape==(801,801)
        table[key]=continuity(h,route(h),seeds,pad,image)
    save('CONTINUITY.json',table)
