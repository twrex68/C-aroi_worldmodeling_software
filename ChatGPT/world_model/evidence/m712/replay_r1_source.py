"""C-017. One stamp 106 mountain comparison. No external installation."""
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
if job!='replay':import landlab
with np.load(src) as f:
    p=f['coords']
    h,w=map(int,f['subdivision'])
    lookup={tuple(q):i for i,q in enumerate(p)}
    lat,lon,south,east=map(float,f['transform'])
    ns=10512070.*np.radians(-south/h)
    ew=10512070.*np.radians(east/w)*np.cos(np.radians(lat+1572*south))
    keys=np.array([[lookup.get((y,x),-1) for x in range(2417,2452)] for y in range(1564,1581)])
    save('INPUT.json',dict(shape=[h,w],pitch=[ns,ew],missing=int((keys<0).sum()),fields=f.files,
         peak=catalog['peak_index'],version=landlab.__version__ if job!='replay' else None,stamp=int(f['source_stamp'][keys].sum()),
         signed=int(f['signed'][keys].sum()),wet=int(f['wet'][keys].sum())))

assert (keys>=0).all()
if job=='replay':
    from retained import replay
    replay(src,keys,out,save)
