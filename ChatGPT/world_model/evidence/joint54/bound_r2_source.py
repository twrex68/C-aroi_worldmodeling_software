"""C-054 plains transfer."""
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
parent=checked(E/'profiles53/build_r2/out/SURFACE.npz','f4779a79c2ad0e31ff8dcb10c84314e7d763bc4b021c79345572f469d5c5147e')
if job in ('build','repeat','control'):
    from world_model.production_research.joint_profiles import solve
    with np.load(parent) as f:data=dict(f)
    seeds=data['wet']|data['edge']
    with np.load(baseline) as f:prior=f['ground']
    with np.load(checked(E/'relief50/build_r3/out/SURFACE.npz','c37892e38b33683e8386c0c8be942546923e3a43939a46002c7b3f2e00c6d31a')) as f:
        assert np.array_equal(f['donors'],data['donors'])
        data['ground'],info=solve(prior,data['ground'],data['proposal'],data['watershed'],seeds,~seeds,float(data['spacing_m']),coupled=job!='control')

    if job!='repeat':
        np.savez_compressed(out/'SURFACE.npz',**data)
        save('BUILD.json',dict(surface=digest(out/'SURFACE.npz'),details=info))
    else:
        with np.load(D/config['build']/'out/SURFACE.npz') as orig:
            assert set(orig.files)==set(data)
            for k in data:np.testing.assert_array_equal(orig[k],data[k])
        save('REPLAY.json',dict(fields=len(data),exact=True))
    sys.exit()
if job=='test':
    from world_model.production_research.test_joint_profiles import test_exclusions,test_recovery
    test_exclusions()
    save('TESTS.json',test_recovery())
if job=='packet':
    sys.path.insert(0,str(D.parent.parent/'loop'))
    from review_batch import generate
    from blind_sheet import make
    p=D/config['verify']/'out'
    assert read(p/'VERIFY.json')['passed']
    for role in ('visual','goal'):
        generate('C-054',role,p/'prior.png',p/'restored.png',out/role,out/(role+'.json'))
    make(dict(parent=p/'prior.png',candidate=p/'restored.png'),[E/'p14river39/prefix_r2/out/Rebuilt_NW_Water.png'],(0,0,641,641),out/'visual'/'rank.png',out/'rank.json')
if job=='profile':
    from sections import breaks,sections
    from analysis_grid import route
    table={}
    for label,src in [('C-050',checked(E/'relief50/build_r3/out/SURFACE.npz','c37892e38b33683e8386c0c8be942546923e3a43939a46002c7b3f2e00c6d31a')),('C-051',baseline),('C-053',parent),('control',D/config['control']/'out/SURFACE.npz'),('proposal',D/config['build']/'out/SURFACE.npz'),('C-054',checked(D/config['build']/'out/SURFACE.npz',read(D/config['build']/'out/BUILD.json')['surface']))]:
        with np.load(src) as f:
            h=f['proposal' if label=='proposal' else 'ground']
            seeds=f['wet']|f['edge']
            pad=int(f['margin'])
        rec=parent if label=='proposal' else route(h)
        if label=='C-050':parent=rec
        table[label]=breaks(h,rec,seeds,pad)
        links,src,p,normal,valid,lower=sections(h,rec,seeds,pad,geometry=True)
        if label=='C-050':
            stations=src
            reference=links
        assert np.array_equal(stations,src) and np.array_equal(reference,links)
        from scipy.ndimage import map_coordinates
        both=lower>0
        for sign in (-1,1):
            a,b,c=[map_coordinates(h,p+sign*k*normal,order=1,mode='nearest') for k in (1.,3.,5.)]
            both &= (b>a)&(b-a>c-b)
        idx=np.full(h.size,-1)
        idx[src]=np.arange(len(src))
        at=np.arange(len(src))
        window=valid&(p>pad+400).all(axis=0)
        eligible=window.copy()
        run=both.copy()
        for _ in range(5):
            at=idx[links[src[at]]]
            eligible &= (at>=0)&window[at]
            run &= both[at]
        table[label]['runs']=[int((run&eligible).sum()),int(eligible.sum())]
    save('PROFILE.json',table)
if job=='regression':
    from world_model.production_research.valley_profiles import construct
    with np.load(baseline) as f:
        h=f['ground']
        seeds=f['wet']|f['edge']
        inside=f['watershed']
        pitch=float(f['spacing_m'])
    result,proposal,_=construct(h,inside,seeds,~seeds,pitch,h)
    with np.load(parent) as ref:
        np.testing.assert_array_equal(result,ref['ground'])
        np.testing.assert_array_equal(proposal,ref['proposal'])
    save('REGRESSION.json',dict(parent='C-053',proposal_exact=True,terrain_exact=True))
if job=='bound':
    from feasibility import probe
    with np.load(parent) as f:
        z=f['ground']
        target=f['proposal']
        seeds=f['wet']|f['edge']
        locked=seeds.copy()
        locked.flat[f['donors']]=True
        pad=int(f['margin'])
    b=D/config['build']/'out'
    with np.load(checked(b/'SURFACE.npz',read(b/'BUILD.json')['surface'])) as f:
        trial=f['ground']
    save('BOUNDS.json',probe(z,target,trial,locked,seeds,pad))
