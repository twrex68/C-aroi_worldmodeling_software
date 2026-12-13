"""C-031. One stamp 106 mountain comparison. No external installation."""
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

job=out.parent.name.split('_')[0]
module=E.parent/'production_research/uplift_valley.py'
if job=='trial':
    from world_model.production_research.test_uplift_valley import run_examples
    result=run_examples()
    if out.parent.name=="trial_r2":
        from world_model.production_research.test_uplift_valley import exercise_bed
        assert exercise_bed()
    if out.parent.name=='trial_r3':
        from world_model.production_research.test_uplift_valley import exercise_join
        assert exercise_join()
    save('TESTS.json',dict(tributary=digest(module.with_name('tributary_uplift.py')),source=digest(module),dependency=digest(module.with_name('valley_refinement.py')),water=digest(module.with_name('upper_valley.py')),result=result))
    sys.exit(0)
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
parent=checked(E/'mt26/build_r5/out/SURFACE.npz','a0645cd3766a39895f6c3884963a174dadf37a0e2dcfbeaa22c712b1efff2f86')
prior=z.copy()
with np.load(parent) as f:
    np.testing.assert_array_equal(f['native'],p[stamp])
    prior[stamp]=f['height']
    earlier_codes=codes.copy()
    earlier_codes[stamp]=f['codes']
older=prior
parent=checked(E/'floor28/build_r2/out/SURFACE.npz','5b17a24b53afbe79a4809ce6e85a602852fc60603dcedde5079e4d0cd5a5dc76')
prior=z.copy()
with np.load(parent) as f:
    np.testing.assert_array_equal(f['native'],p[stamp])
    prior[stamp]=f['height']
    pcodes=codes.copy()
    pcodes[stamp]=f['codes']
version=out.parent.name.split('_')[1]
surface=D/('build_'+version)/'out/SURFACE.npz'
if job=='bed':
    from bed_replay import run
    run(globals())
if job=='carve':
    from replay import run
    run(globals())
if job in ('build','trace'):
    from refine import build
    build(globals())
if job in ('build','plate'):
    from show106 import draw
    from assess import assess
    from extra106 import review
    draw(globals(),surface)
    assess(globals(),surface)
    review(globals(),surface)
if job=='verify':
    from check106 import check
    check(globals(),surface,version)













