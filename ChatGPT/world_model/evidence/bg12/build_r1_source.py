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
