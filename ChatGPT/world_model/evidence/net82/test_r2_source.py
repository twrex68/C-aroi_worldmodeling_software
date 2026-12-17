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

from scipy.spatial import cKDTree
import cearoi_metric_v1 as metric
from cearoi_native_geom_v1 import NativeTransform
from numba import njit
from heapq import heappop,heappush
hood=np.ones((3,3),bool)
Y0,X0=760,1200
sl=np.s_[Y0:4050,X0:4710]
M=np.array(read(rec/'lp_authored_rivers_20261215/registration.json')['map_xy1_to_source_xy'])
tr=NativeTransform.from_json(RF/'c1/refit_drymatched_20260918/lp/candidate_transform.json')
folder=D/'survey_r1/out'
with np.load(folder/'source.npz') as f:lbl=f['lbl'][sl].copy();wc=f['wc'][sl].copy();ink=f['ink'][sl].copy()
H,W=wc.shape
n=H*W
def native(y,x):
    x,y=2*np.linalg.solve(M[:,:2],np.stack(np.broadcast_arrays(x+X0-M[0,2],y+Y0-M[1,2])).reshape(2,-1))
    return np.rint(y).astype(int),np.rint(x).astype(int)
def sample(a):
    result=np.empty((H,W),a.dtype)
    for t in range(0,H,128):
        y,x=native(np.arange(t,min(t+128,H))[:,None],np.arange(W)[None,:])
        assert y.min()>=0 and x.min()>=0 and y.max()<a.shape[0] and x.max()<a.shape[1]
        result[t:t+128]=a[y,x].reshape(-1,W)
    return result

with np.load(D/'prep_r1/out/input.npz') as f:
    z=f['v13'].astype(float);cls=f['cls'];rift=f['rim']
with np.load(D/'graph_r2/out/graph.npz') as f:
    group=f['group'];body=f['body'];signed=f['signed']
info=read(D/'graph_r2/out/network.json')
level={int(k):v for k,v in info['levels'].items()}
# Local physical sampling on the registered map.
def latlon(y,x):
    x,y=2*np.linalg.solve(M[:,:2],np.stack(np.broadcast_arrays(x+X0-M[0,2],y+Y0-M[1,2])).reshape(2,-1))
    return tr.latlon(y,x)
row=np.arange(H)
lat,lon=latlon(row,W//2)
dy=metric.gc_km(lat,lon,*latlon(row+1,W//2))
dx=metric.gc_km(lat,lon,*latlon(row,W//2+1))
pitch=np.mean([dy,dx])
body=np.load(D/'land_r3/out/water.npy')
wet=body>0
frame=np.zeros_like(wet);frame[[0,-1]]=True;frame[:,[0,-1]]=True

with np.load(D/'land_r3/out/controls.npz') as f:net=f['net'];levels=f['levels']
fixed=net|wet|frame
base=np.load(D/'land_r3/out/terrain.npy')
@njit
def route(z,stop,dx,dy):
    h,w=z.shape
    result=np.arange(z.size,dtype=np.int32)
    for i in range(z.size):
        if stop.flat[i]:continue
        y,x=divmod(i,w)
        best=0.
        for a in range(-1,2):
            for b in range(-1,2):
                if not (a or b):continue
                j=i+a*w+b
                v=(z.flat[i]-z.flat[j])/np.hypot(a*dy[y],b*dx[y])
                if v>best:best=v;result[i]=j
    return result
@njit
def guard(z,q,noise,dx,dy):
    h,w=z.shape
    alpha=np.ones(z.size)
    for i,j in enumerate(q):
        if i==j:continue
        y,x=divmod(i,w)
        u,v=divmod(j,w)
        f=1./np.hypot((u-y)*dy[y],(v-x)*dx[y])
        best=(z.flat[i]-z.flat[j])*f
        # A lower bound on each grade advantage, even if any of the
        # three perturbations are later reduced independently.
        for a in range(-1,2):
            for b in range(-1,2):
                k=i+a*w+b
                if k==j:continue
                g=0. if i==k else 1./np.hypot(a*dy[y],b*dx[y])
                margin=best-(z.flat[i]-z.flat[k])*g
                harm=max(0.,(g-f)*noise.flat[i])+max(0.,f*noise.flat[j])+max(0.,-g*noise.flat[k])
                if harm<=0.:continue
                cap=max(0.,.95*margin/harm)
                alpha[i]=min(alpha[i],cap)
                alpha[j]=min(alpha[j],cap)
                alpha[k]=min(alpha[k],cap)
    return alpha.reshape(h,w)
def ends(q):
    r=q.copy()
    for _ in range(28):
        a=r[r]
        if np.array_equal(r,a):break
        r=a
    assert np.array_equal(r,q[r])
    return r
def graph(z):
    q=route(z,wet|frame,dx,dy)
    r=ends(q)
    dry=(~(wet|frame)).ravel()
    pit=dry&(q==np.arange(n,dtype=np.int32))
    return q,r,dict(pits=int(pit.sum()),trapped=int(pit[r].sum()),rim=int((dry&frame.ravel()[r]).sum()))

q,r,ref=graph(base)
rows=dict(original=ref)
controls=read(D/'land_r3/out/controls.json')
bygroup={}
for c in controls:
    bygroup[c['group']]=c['receiving']
def verify(z,q,r):
    report={}
    for i in [1,2,3,4,5,7,8]:
        shore=nd.binary_dilation(body==i,hood)&~wet
        exits=shore&(z<level[i])
        report[i]=dict(cells=int(exits.sum()),clusters=nd.label(exits,hood)[1],targets=np.unique(body.flat[r[exits.ravel()]]).tolist(),groups=np.unique(group[exits]).tolist())
    target=np.zeros(group.max()+1,int)
    for i,value in bygroup.items():target[i]=value
    bad=net.ravel()&(target[group.ravel()]!=body.flat[r])
    yy,xx=np.where(net)
    same=group[yy,xx]==group.flat[q[net.ravel()]]
    return dict(unassigned=int((ink&~(net|wet)).sum()),cross_group=int((~same&~wet.flat[q[net.ravel()]]).sum()),contact=int((~same).sum()),lakes=report,wrong=int(bad.sum()),groups=np.unique(group.flat[bad]).tolist(),lost=int((~(net|wet).ravel()[q[net.ravel()]]).sum()),ink=int(ink.sum()),ink_pits=int((~(wet|frame).ravel()[r[ink.ravel()]]).sum()),ink_rim=int(frame.ravel()[r[ink.ravel()]].sum()))
rows['controls']=verify(base,q,r)
save('tests.json',rows)
from scipy.ndimage import gaussian_filter
for seed in [27,91,14]:
    rng=np.random.default_rng(seed)
    # A regional band only. No claim of fine detail below the sampling pitch.
    proposal=gaussian_filter(rng.normal(size=(H,W)),1.2)
    proposal-=gaussian_filter(proposal,4)
    proposal*=3./proposal.std()
    if seed==14:
        import cearoi_operators_v1 as OPS,l3_detail_candidates_v1 as R1,l3_detail_round2_v1 as R2,cearoi_districts_loader_v1 as L
        L.RF=RF;L.GENERATIONS={k:RF/p.name for k,p in L.GENERATIONS.items()};L.CONTRACTS=RF/L.CONTRACTS.name;L.FREEZE=RF/L.FREEZE.name
        district=L.load_districts('lp',generation='v9',purpose='terrain')['district']
        plate=np.empty((H,W),district.dtype)
        for t in range(0,H,128):
            y,x=native(np.arange(t,min(t+128,H))[:,None],np.arange(W)[None,:])
            plate[t:t+128]=district[y//96,x//96].reshape(-1,W)
        a=R1.class_field(plate,R2.AMP2,(H,W))*.6
        z1,_=OPS.op_fabric(base.astype(np.float32),a,8.,float(pitch),'lp-repilot',protect=nd.binary_dilation(fixed,hood))
        proposal=z1.astype(float)-base.astype(np.float32)
    proposal[nd.binary_dilation(fixed,hood)]=0.
    loose,rl,stats=graph(base+proposal)
    stats.update(rms=float(np.mean(proposal[~fixed]**2)**.5),changed=int((q!=loose).sum()),destination=int((r!=rl).sum()))
    amp=guard(base,q,proposal,dx,dy)
    delta=proposal*amp
    actual=base+delta
    strict,rs,v=graph(actual)
    v.update(changed=int((strict!=q).sum()),destination=int((rs!=r).sum()),max_m=float(abs(delta).max()),active=int(((abs(delta)>.01)&~fixed).sum()),eligible=int((~fixed).sum()),rms=float(np.mean(delta[~fixed]**2)**.5),median=float(np.median(abs(delta[~fixed]))),frozen=int(((actual!=base)&fixed).sum()))
    rows[seed]=dict(raw=stats,guarded=v)
    save('tests.json',rows)
    assert np.array_equal(strict,q) and np.array_equal(rs,r) and not v['frozen']
    if seed==27:np.save(out/'texture.npy',actual)

c=rows["controls"]
assert not (c["wrong"] or c["lost"] or c["cross_group"])
for i,gs in [(2,[32]),(3,[22]),(4,[91,92]),(5,[125])]:
    assert c["lakes"][i]["groups"]==gs and c["lakes"][i]["clusters"]==len(gs)
