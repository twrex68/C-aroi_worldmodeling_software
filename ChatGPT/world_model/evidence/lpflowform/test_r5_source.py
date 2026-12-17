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
from world_model.production_research.tributary_quality import require_geometry, StraightTributary
from world_model.production_research.channel_network import forest

def audit():
    base=root/'ChatGPT/world_model/evidence'
    with np.load(checked(base/'rc21/chart_r2/out/CHART.npz','505a1290b7ccf24443a4d63e02dcb331c21880d19ba4c1f1771052f1b5ab34bd')) as f:
        halo=f['parent_halo_m'][:,390:]
        fixed=f['fixed'][:,390:]
        protected=f['protected'][:,390:]
    source=halo[1:-1,1:-1]
    h,w=source.shape
    pilot=np.load(checked(base/'jn21/candidate_r1/out/PLAIN.npy',read(E/'jn21/candidate_r1/out/GENERATION.json')['plain_sha256']))
    assert np.array_equal(source[fixed],pilot[fixed])
    result={}
    with np.load(checked(E/'e024rake47/build_r2/out/SURFACE.npz','f32f3957dc1cfa1204105561de4ffec6e0fd1dcc0300939269c4b994fe948be2')) as f:
        for name in ('level','rolling'):
            def field(k):return f[name+'_'+k]
            try:
                require_geometry((h,w),field('donors'),field('receivers'),field('counts'),50.,~fixed)
            except StraightTributary as err:
                runs=err.runs
            rows=[]
            for r in runs:
                a,b=r['start'],r['end']
                dy,dx=(np.subtract(b,a)//r['steps']).tolist()
                y,x=np.array(a)[:,None]+np.array([dy,dx])[:,None]*np.arange(r['steps']+1)
                drop=np.diff(source[y,x])
                slope=-drop/np.hypot(dy,dx)
                u,v=y[:-1]+1,x[:-1]+1
                best=np.maximum.reduce([(halo[u,v]-halo[u+i,v+j])/np.hypot(i,j)
                      for i in (-1,0,1) for j in (-1,0,1) if i or j])
                if fixed[y,x].all():
                    def flank(z,side):
                        yy,xx=y[:-1]+dx*side,x[:-1]-dy*side
                        if min(yy.min(),xx.min())<0 or yy.max()>=h or xx.max()>=w:return None
                        return dict(fixed=int(fixed[yy,xx].sum()),rise=np.percentile(z[yy,xx]-z[y[:-1],x[:-1]],[0,50,100]).tolist())
                    r.update(parent=[flank(source,s) for s in (-1,1)],plain=[flank(pilot,s) for s in (-1,1)],
                             drop=np.percentile(-drop,[0,50,100]).tolist(),aligned_steps=int(((slope>0)&(slope==best)).sum()))
                rows.append(dict(**r,locked=bool(fixed[y,x].all()),protected=bool(protected[y,x].all()),
                    pilot_equal=bool(np.array_equal(source[y,x],pilot[y,x])),
                    source_aligned=bool(((slope>0)&(slope==best)).all()),
                    on_native_axis=bool((dx==0 and a[1]%39==19) or (dy==0 and a[0]%45==22))))
            result[name]=dict(total=len(rows),**{k:sum(r[k] for r in rows) for k in ('locked','protected','pilot_equal','source_aligned','on_native_axis')},
                inherited=sum(r['source_aligned'] and r['locked'] for r in rows))
            save(name+'.json',rows)
    save('SOURCE.json',result)

if out.parent.name.startswith('audit'):
    audit()
    sys.exit()
from world_model.production_research import test_flow_form as flow
from world_model.production_research import test_tributary_quality as quality
from world_model.production_research import test_channel_network, test_valley_spacing, test_channel_tangents
flow.test_edge()
rows=[]
for row in flow.trials():
    rows.append(row)
    save('TRIALS.json',rows)
quality.test_generators()
quality.test_runs()
test_channel_network.test_regression()
test_valley_spacing.test_spacing()
test_channel_tangents.test_tangents()
save('RESULT.json',dict(passed=True,held=sum('held_m' in r for r in rows)))
assert len(rows)==12 and all('offset_m' in r for r in rows)
flow.test_spill()
flow.test_public()
save('INTEGRATION.json',dict(passed=True,hashes={p.stem:digest(p) for p in (E.parent/'production_research').glob('*.py') if p.stem in ('flow_form','test_flow_form','channel_network','channel_tangents','valley_spacing','tributary_quality')}))
