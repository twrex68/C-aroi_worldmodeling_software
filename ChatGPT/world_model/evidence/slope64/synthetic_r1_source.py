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
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,obj): (out/p).write_text(json.dumps(obj,ensure_ascii=False,indent=1),encoding='utf-8')
import traceback
sys.excepthook=lambda a,b,c:(out/'FAILURE.txt').write_text(''.join(traceback.format_exception(a,b,c)),encoding='utf8')

import hashlib

from valley_sides import shape,restore
from world_model.evidence.e024rake47.trace_network import count
from world_model.evidence.e024rake47.check import route
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def links(z):
    w=z.shape[1]
    y,x=np.divmod(route(np.pad(z,1,constant_values=np.inf))[1:-1,1:-1],w+2)
    return ((y-1)*w+x-1).ravel()
def graph(z,term):
    q=links(z)
    q[term.ravel()]=np.flatnonzero(term)
    area,n=count(q,np.ones(z.size,bool),term.ravel())
    assert n==z.size and area[term.ravel()].sum()==z.size
    return q,area
save('module.json',sha(D/'valley_sides.py'))

results={}
for name,spacing in [('valley',50),('confluence',50),('low',50),('tie',50),('fine',25)]:
    y,x=np.indices((193,257))
    x=x-128
    axis=11*np.sin(y/42.)
    gap=np.maximum(0.,(100-y)*.5) if name=='confluence' else 0.
    dist=np.abs(np.abs(x-axis)-gap)
    z=40.+.55*(192-y)+1.7*np.hypot(dist,2)
    if name=='low':z=40.+1e-9*(192-y)+.07*np.abs(x)
    if name=='tie':z=40.+(192-y)+(np.sqrt(2)-1)*np.abs(x)
    # Continuous open boundary at the downstream end.
    term=y==192
    q,area=graph(z,term)
    lock=term|((y>35)&(y<56)&(x>0)&(x<12))
    outputs=[]
    for dtype in (np.int32,np.int64):
        a=shape(z,q.astype(dtype),area,lock,spacing)
        assert np.array_equal(a[lock],z[lock]) and np.array_equal(graph(a,term)[0],q)
        outputs.append(a)
        damaged=a.copy()
        damaged[90,130]=-500
        assert links(damaged)[90*257+130]!=q[90*257+130]
        restore(z.ravel(),damaged.ravel(),q.astype(dtype),term.ravel(),257)
        assert np.array_equal(graph(damaged,term)[0],q)
    assert np.array_equal(*outputs)
    results[name]=dict(n=z.size,changed=int((z!=a).sum()),max_m=float(abs(z-a).max()),max_area=int(area.max()),ties_and_index_widths_exact=True)
    save('synthetic.json',results)
