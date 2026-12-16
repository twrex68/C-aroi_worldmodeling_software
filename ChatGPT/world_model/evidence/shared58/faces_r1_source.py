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
declared.require_inside('lp',[5740,5112,5929,5342],root=R)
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
for p,d in read(D/'inputs.json').items():
    checked(D/p,d)
# Require clearance of the whole test support in both registered observation layers.
A=E/'atlas14/ink_r1/out'
M=np.array(read(A/'registration.json')['map_xy1_to_source_xy'])
sight={}
with np.load(A/'observations.npz') as obs:
    for name in ('source_mask','source_unfiltered'):
        yy,xx=np.where(obs[name])
        p=np.linalg.solve(M[:,:2],np.array([xx,yy])-M[:,2,None])[::-1].T*2
        margin=np.max(abs(p-[5844,5316])*np.array(read(E/'plain48/build_r3/out/NATIVE.json')['step']),axis=1)
        sight[name]=dict(inside=int((margin<=48025).sum()),clearance_m=float(margin.min()-48025))
save('INK.json',sight)
assert not any(v['inside'] for v in sight.values()),'Potential authored river contact'
from world_model.evidence.e024rake47.survey import drainage
from world_model.evidence.e024rake47.check import route
from world_model.production_research.channel_network import connected_surface,forest
from world_model.evidence.e024rake47.trace_network import count
g=dict(np.load(E/'basin57/build_r3/out/SURFACE.npz'))
frame=read(E/'plain48/build_r3/out/NATIVE.json')
center=np.array(frame['center'])
step=np.array(frame['step'])
src=read(E/'rc21/bind_r1/out/C2.json')['sources']
def source(k):return checked(R/src[k]['path'],src[k]['sha256'])
cy,cx=center
box=np.s_[cy-24:cy+25,cx-24:cx+25]
z=np.load(source('parent'),mmap_mode='r')[box].astype(float)
assert (np.load(source('partition'))['cls'][box]>=4).all()
N=1921;mid=960
old=np.s_[200:-200,200:-200];cut=np.s_[320:-320,320:-320]
wet=np.pad(g['wet'],200)
ref=np.pad(g['ground'],200,mode='reflect')
Y,X=np.indices(ref.shape)
r=np.maximum(abs(Y-mid),abs(X-mid))
mask=np.zeros_like(wet)
masks=dict(np.load(T/'basin_r1/out/masks.npz'))
for b in masks.values():mask[cut]|=b
pinned=nd.maximum_filter(mask,5)
points=(np.indices(z.shape).reshape(2,-1).T-24)*step/50+mid
radius=np.abs(points-mid).max(1)
rec=drainage(z)
def edges(rad):return np.flatnonzero((radius<=rad)!=(radius[rec]<=rad))
def xy(p):return tuple(p.T)
def line(i):
    j=rec[i]
    a,b=np.rint(points[[i,j]]).astype(int)
    t=np.linspace(0.,1.,max(abs(a-b))+1)
    return np.rint(a+(b-a)*t[:,None]).astype(int),z.flat[i]+(z.flat[j]-z.flat[i])*t

# Compare the overlapping neighbor exports. Retain ALL discrepancies even
# outside each strip's shared face, with local and global addresses.
for job in ('verify_r3','verify_r2'):
    folder=D/job/'out'
    source_record=read(folder/'source.json')
    src=checked(D/source_record['folder']/'surface.npz',source_record['sha256'])
    h=np.load(src)['ground']
    def receiver(a,y,x):
        target=route(np.pad(a,1,constant_values=np.inf))[1:-1,1:-1]
        i,j=np.divmod(target,a.shape[1]+2)
        return (i+y-1)*N+j+x-1
    actual=receiver(h,0,0)
    results=[];errors=[];covered=np.zeros_like(wet)
    for axis in (0,1):
        for face in (200,1720):
            with np.load(folder/('neighbor%d_%d.npz'%(axis,face))) as t:
                local=t['height'];y,x=map(int,t['origin'])
                s=np.s_[y:y+len(local),x:x+local.shape[1]]
                assert np.array_equal(local,h[s])
                links=receiver(local,y,x)
                assert np.array_equal(links,t['receiver'])
                active=(r[s]==760)
                intended=active&((Y if axis==0 else X)[s]==face)
                covered[s]|=intended
                bad=(links!=actual[s])&active
                for a,b in np.argwhere(bad):
                    errors.append(dict(axis=axis,face=face,global_yx=[int(y+a),int(x+b)],local_yx=[int(a),int(b)],at_crop_edge=bool(a==0 or b==0 or a==len(local)-1 or b==local.shape[1]-1),on_face=bool(intended[a,b]),full=int(actual[s][a,b]),strip=int(links[a,b])))
                results.append(dict(axis=axis,face=face,stations=int(intended.sum()),errors=int((bad&intended).sum())))
    assert np.array_equal(covered,r==760)
    save(job+'.json',dict(unique=int(covered.sum()),faces=results,all_discrepancies=errors))
    # Provide downstream consumers with the actual common two-sided stencil.
    yy,xx=np.where(covered)
    I,J=np.indices((3,3))
    np.savez_compressed(out/(job+'_faces.npz'),row=yy,col=xx,height_m=h[yy[:,None,None]+I-1,xx[:,None,None]+J-1],receiver=actual[covered],center_native=center,pitch_m=50)
