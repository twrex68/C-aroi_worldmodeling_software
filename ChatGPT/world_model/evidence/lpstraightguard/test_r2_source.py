"""Read-only geometry regression on LP-E024."""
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
from world_model.production_research import test_tributary_quality as quality
from world_model.production_research import test_channel_network, test_valley_spacing

path=checked(E/'e024rake47/build_r2/out/SURFACE.npz','f32f3957dc1cfa1204105561de4ffec6e0fd1dcc0300939269c4b994fe948be2')
with np.load(path) as archive:
    for name in ('level','rolling'):
        def field(key):return archive[name+'_'+key]
        y,x=map(int,field('origin'))
        edit=np.zeros_like(field('watershed'),dtype=bool)
        mobile=field('mobile')
        edit[y:y+len(mobile),x:x+mobile.shape[1]]=mobile
        try:
            quality.require_geometry(edit.shape,field('donors'),field('receivers'),field('counts'),50.,edit)
            runs=[]
        except quality.StraightTributary as err:
            runs=err.runs
        for run in runs:
            for key in ('start','end'):
                i,j=run[key]
                run[key+'_local']=[i-y,j-x]
        save(name+'.json',dict(origin=[y,x],total=len(runs),runs=runs))
        if name=='level':assert runs
quality.test_runs()
quality.test_generators()
test_channel_network.test_regression()
test_valley_spacing.test_spacing()
save('RESULT.json',dict(passed=True,archive=digest(path),modules={p.stem:digest(p) for p in (E.parent/'production_research').glob('*.py') if p.stem.removeprefix('test_') in ('tributary_quality','channel_network','valley_spacing')}))
from world_model.terrain_quality import check_publication_sources
files={'drainage/joined.npz':(path,{'sha256':digest(path)})}
quality.rejected(check_publication_sources,files,{'spacing_m':50.})
probe=args.work/'bent.npz'
np.savez(probe,watershed=np.ones((21,21),bool),spacing_m=50.,
         donors=np.r_[0:10,10:220:21],receivers=np.r_[1:11,31:241:21],counts=np.full(20,500))
check_publication_sources({'drainage/bent.npz':(probe,{'sha256':digest(probe)})},{})
save('PUBLICATION.json',dict(held_archive=True,bent_passed=True,source=digest(E.parent/'terrain_quality.py')))
