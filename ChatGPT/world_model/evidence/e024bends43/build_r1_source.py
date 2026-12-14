"""C-043. Transfer test on LP-E024."""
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
barred=(y//45+4048<4070)|(x//39+3744>=3760)|np.isin(ranges[y//45,x//39],[4,5])
free=~(fixed|barred)
distance=distance_transform_edt(free)
job=out.parent.name.split('_')[0]
if job=='bends':
    from bends import assess
    assess(D,digest,save)
elif job=='export':
    from view_paths import export
    export(D,save,read,digest)
elif job=='survey':
    save('SURVEY.json',dict(available=int(free.sum()),max_buffer=float(distance.max()),routes={str(k):survey(z,distance>k) for k in [0,12,35,65]}))
else:
    from transfer import run
    run(z,free,distance,job,D,out,save,read,digest)
