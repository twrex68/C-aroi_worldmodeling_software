"""One-basin regional guidance. No terrain or receiver products for fine units."""
from pathlib import Path
import argparse, os, json, hashlib, sys, traceback
parser=argparse.ArgumentParser()
for key in ('root','work','out'):
    parser.add_argument('--'+key,type=Path,required=True)
args=parser.parse_args()
out=args.out
out.mkdir()
def failed(kind,value,tb):
    (out/'FAILURE.txt').write_text(''.join(traceback.format_exception(kind,value,tb)),encoding='utf8')
sys.excepthook=failed
import numpy as np
from world_model.obligations import declared
box=[1778,5379,1963,5775]
declared.require_inside('lp',box,root=Path(os.environ['CEAROI_ROOT']))
import landlab
from landlab import RasterModelGrid,NodeStatus
from landlab.components import FlowDirectorD8
from landlab.components.flow_accum.flow_accum_bw import flow_accumulation
from scipy.ndimage import gaussian_filter, map_coordinates, distance_transform_edt
D=Path(__file__).parent
def save(name,record):
    (out/name).write_text(json.dumps(record,indent=2,allow_nan=False),encoding='utf8')
def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
path=Path('F:/LP-terrain/restart/hill-country/19-58-and-19-59-ordinary-025296396fae/terrain-and-drainage.npz')
assert digest(path)=='a0bb0f9b05fc1a96c263953b5bebb7f6f5071b53958617bf7a9e6ad2990cdafe'
with np.load(path) as src:
    p=src['coords'].astype(int)
    z=src['height'].astype(float)
    t=int(src['terminal_index'])
    r,c=map(int,src['terminal_rc'])
    lat,lon,dy,dx=map(float,src['chart'])
n,h,w=z.shape
save('source.json',dict(landlab=landlab.__version__,shape=list(z.shape),bounds=[p.min(0).tolist(),p.max(0).tolist()],
    chart=[lat,lon,dy,dx],terminal=[*p[t].tolist(),r,c],datum=z[t,r,c],count=int(np.isfinite(z).sum())))
assert (p>=box[:2]).all() and (p<box[2:]).all()
assert [*p[t],r,c]==[1783,5385,44,6] and z[t,r,c]==112.73879279125505
assert np.isfinite(z).sum()==11427076 and dy>0 and dx>0
if out.parent.name.startswith('build'):
    from regional import solve
    for label,shift in [('main',0.),('shift',200.)]:
        fields,frame,test,stats=solve(p,z,t,r,c,(lat,lon,dy,dx),shift)
        np.savez_compressed(out/(label+'.npz'),**fields)
        np.savez_compressed(out/(label+'_diagnostic.npz'),**test)
        save(label+'.json',dict(grid=frame,metrics=stats,fields_sha256=digest(out/(label+'.npz')),
            proof_sha256=digest(out/(label+'_diagnostic.npz'))))
if out.parent.name.startswith('check'):
    from sample import Guide
    from collections import deque
    from scipy.stats import spearmanr
    from scipy.spatial import cKDTree
    source=D/'build_r1/out'
    edge=D.parent/'dc12/charts_r1/out/chart7.npz'
    assert digest(edge)=='92a3bd4ba651f2ee9234981d011ac0922e6ec9678741afc7b7f118e8a2c35d9c'
    with np.load(edge) as f:
        ix=f['edge'].astype(int)
        area=f['area']
    tile,inside=np.divmod(ix,h*w)
    yy,xx=np.divmod(inside,w)
    latitude=lat-(p[tile,0]*h+yy+.5-h/2)*dy
    longitude=lon+(p[tile,1]*w+xx+.5-w/2)*dx
    trunk=(area>=100)&(tile!=t)
    off=(area<1)&(tile!=t)
    reports={}
    samples=[]
    for label in ('main','shift'):
        guide=Guide(source,label)
        frame=guide.grid
        proof=source/(label+'_diagnostic.npz')
        assert digest(proof)==json.loads((source/(label+'.json')).read_text())['proof_sha256']
        with np.load(proof) as f:
            active=f['active']
            rec=f['receiver']
            cell=f['area_m2']
            acc=f['contributing_m2']
        root=frame['outlet_index']
        ids=np.flatnonzero(active)
        donors=ids[ids!=root]
        H,W=frame['shape']
        assert np.max(abs(donors//W-rec[donors]//W))<=1
        assert np.max(abs(donors%W-rec[donors]%W))<=1
        assert np.all(active[rec[ids]]) and rec[root]==root
        assert abs(root//W*400+frame['south_m'])<=200 and abs(root%W*400+frame['west_m'])<=200
        degree=np.bincount(rec[donors],minlength=len(active))
        q=deque(np.flatnonzero(active&(degree==0)))
        rebuilt=cell.copy()
        visited=0
        while q:
            i=q.popleft()
            visited+=1
            j=rec[i]
            if i!=root:
                rebuilt[j]+=rebuilt[i]
                degree[j]-=1
                if degree[j]==0:q.append(j)
        assert visited==len(ids) and abs(rebuilt[root]/1e6-24443.2970945663)<1e-5
        np.testing.assert_allclose(rebuilt[ids],acc[ids],rtol=1e-10)
        s=guide.sample(latitude,longitude)
        samples.append(s)
        assert all(float(v)==0 for v in guide.sample(0,0).values())
        assert (s['basin_weight']>0).all()
        branch=np.flatnonzero(active&(acc>=1e8))
        pts=np.column_stack((frame['south_m']+400*(branch//W),frame['west_m']+400*(branch%W)))
        fine=np.column_stack(((latitude[trunk]-frame['origin_lat_deg'])*frame['metres_per_degree'],
            (longitude[trunk]-frame['origin_lon_deg'])*frame['metres_per_degree']*np.cos(np.deg2rad(frame['standard_parallel_deg']))))
        dist=cKDTree(pts).query(fine)[0]
        tr=float(np.median(s['corridor_weight'][trunk]))
        small=float(np.median(s['corridor_weight'][off]))
        assert tr>small
        reports[label]=dict(visited=visited,outlet_km2=rebuilt[root]/1e6,trunk_weight=tr,minor_weight=small,
            distance_m_p50_p90_p99=np.percentile(dist,[50,90,99]).tolist(),within_1200m=float((dist<=1200).mean()),
            rank_over_1km2=float(spearmanr(s['relative_flow'][area>=1],area[area>=1]).statistic))
    reports['edges']=len(area)
    reports['major']=int(trunk.sum())
    reports['shift_absolute_p50_p95']={key:np.percentile(abs(samples[0][key]-samples[1][key]),[50,95]).tolist() for key in samples[0]}
    save('CHECK.json',reports)
