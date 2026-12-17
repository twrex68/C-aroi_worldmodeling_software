from pathlib import Path
import argparse,os,sys,json,csv
import numpy as np
from world_model.obligations import declared
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path)
args=ap.parse_args()
out=args.out
out.mkdir()
D=Path(__file__).resolve().parent
W=D.parents[1]
R=Path(os.environ['CEAROI_ROOT'])
RF=R/'v3_new_world/modeling/intermediates/rf1'
declared.require_inside('lp',[0,0,7572,8192],root=R)
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,obj): (out/p).write_text(json.dumps(obj,ensure_ascii=False,indent=1),encoding='utf-8')
import traceback
sys.excepthook=lambda a,b,c:(out/'FAILURE.txt').write_text(''.join(traceback.format_exception(a,b,c)),encoding='utf8')

import hashlib
from scipy import ndimage as nd
from PIL import Image
E=D.parent;T=E/'tracks15'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def checked(p,d):
    assert sha(p)==d,p
    return p



rec=W/'obligations/records'
auth=read(rec/'lp_geography_20261216/scope.json')

with np.load(D/'survey_r1/out/source.npz') as f:lbl,wc,ink=f['lbl'],f['wc'],f['ink']
sizes=np.bincount(lbl.ravel());ws=np.bincount(wc.ravel())
from scipy.spatial import cKDTree
valid=(wc>0)&(ws[wc]>500)
edge=valid&~nd.binary_erosion(valid)
shore=np.argwhere(edge)
tree=cKDTree(shore)
coords=np.argwhere(lbl>0)
keys=lbl[tuple(coords.T)]
rows={}
for k in np.unique(keys):
    if sizes[k]<8:continue
    c=coords[keys==k]
    d,j=tree.query(c)
    pos=np.argmin(d)
    q=shore[j[pos]]
    if d[pos]<=3:continue
    a=coords[(keys!=k)&(sizes[keys]>=50)]
    e,m=cKDTree(a).query(c)
    p=e.argmin()
    rows[int(k)]=dict(n=len(c),water=int(wc[tuple(q)]),gap=round(float(d[pos]),2),xy=c[pos,::-1].tolist(),near=int(lbl[tuple(a[m[p]])]),dist=round(float(e[p]),2),line=c[p,::-1].tolist(),other=a[m[p],::-1].tolist())
save('gaps.json',rows)
save('bodies.json',{int(i):int(ws[i]) for i in np.unique(wc[edge])})
