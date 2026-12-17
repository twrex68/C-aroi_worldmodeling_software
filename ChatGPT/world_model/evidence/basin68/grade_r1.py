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
declared.require_inside('lp',[3552,5472,4128,5856],root=R)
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

from world_model.evidence.e024rake47.survey import drainage,paths
from world_model.lp_level_plain_bindings import AcceptedPlains
from cearoi_native_geom_v1 import NativeTransform
box=[3648,5472,3744,5664]
top,left,bottom,right=box
sl=np.s_[top:bottom,left:right]
src=read(E/'rc21/bind_r1/out/C2.json')['sources']
def source(k):return checked(R/src[k]['path'],src[k]['sha256'])

from catchments import endpoints
from world_model.evidence.e024rake47.check import route
large=np.load(source('parent'),mmap_mode='r')[3552:4128,5472:5856].astype(float)
down=drainage(large)
roots=endpoints(down)
with np.load(source('partition')) as f:classes=f['cls'][3552:4128,5472:5856]
def nid(yx):
    a,b=np.asarray(yx)-[3552,5472]
    assert 0<a<575 and 0<b<383
    return int(384*a+b)
def yx(i):
    return [int(i//384+3552),int(i%384+5472)]
def check(tag,B,rows,site,top):
    line=np.array([nid([top+i//192,5472+i%192]) for i in site['line']])
    assert np.array_equal(down[line[:-1]],line[1:])
    with np.load(checked(B/'surface.npz',read(B/'hash.json'))) as f:
        wet=f['wet'];edge=f['edge'];h=f['ground'];st=f['station'];axis=f['axis']
    n=h.shape[0];mid=n//2
    q=route(h).ravel()
    q[(wet|edge).ravel()]=np.flatnonzero(wet|edge)
    assert np.array_equal(q,np.load(B/'regional.npz')['receiver'])
    end=endpoints(q)
    center=np.array([top+site['y'],5567.5])
    step=np.array(site['step'])
    def handoff(t):
        if wet.flat[t]:return line[-1]
        return nid(np.rint(center+(np.array(divmod(t,n))-mid)*50/step).astype(int))
    donor=np.array([nid(r['source']) for r in rows])
    blocked=down.copy()
    blocked[donor]=donor
    first=endpoints(blocked)
    local=np.flatnonzero(np.isin(first,donor))
    physical=(np.array([yx(i) for i in local])-center)*step
    pixels=np.rint(physical/50).astype(int)+mid
    keep=((pixels>0)&(pixels<n-1)).all(axis=1)
    tests=local[keep]
    terminal=end[pixels[keep]@[n,1]]
    fine=np.array([handoff(t) for t in terminal])
    # Treat a river entry separately from a direct dry crossing.
    data=[]
    for i,r in zip(donor,rows):
        assert down[i]==nid(r['receiver'])
        if r['trunk']:continue
        mask=first[tests]==i
        at=np.flatnonzero(tests==i)
        assert len(at)==1
        t=int(terminal[at[0]])
        u=int(fine[at[0]])
        assert roots[nid(r['outlet'])]==roots[i]
        proj=int(roots[u])
        assert down[proj]==proj
        merged=bool(wet.flat[t])
        a,b=divmod(t,n)
        passed=r['crossed']
        if not passed and merged:
            passed=bool(np.any((axis[st[a,b]:,1]<mid)!=(r['source'][1]<5568)))
        jump=None if merged else float(large.flat[u]-h.flat[t])
        a0=u
        bracket=None
        if not merged:
            # Restrict to the same D8 edge. Never search another branch.
            b0=down[a0]
            dh=large.flat[a0]-large.flat[b0]
            bracket=dict(first=yx(a0),receiver=yx(b0),edge_m=float(h.flat[t]),start_m=float(large.flat[a0]),end_m=float(large.flat[b0]),downhill=bool(large.flat[b0]<h.flat[t]),fraction=float(jump/dh) if dh>0 and 0<=jump<dh else None)
        data.append(dict(bracket=bracket,projected_jump_m=jump,source=yx(i),native_terminal=yx(roots[i]),regional_terminal=yx(proj),terminal_m=float(large.flat[proj]),partition=int(classes.flat[proj]),river=merged,edge_yx=None if merged else [a,b],same_terminal=bool(roots[i]==proj),crossed_including_wet=passed,regional_contributors=int((first==i).sum()),tested=int(mask.sum()),same=int((roots[fine[mask]]==roots[i]).sum())))
    save(tag+'.json',data)
    return dict(secondary=len(data),crossed=sum(r['crossed_including_wet'] for r in data),same=sum(r['same_terminal'] for r in data),wet=sum(r['river'] for r in data),sampled=sum(r['tested'] for r in data),agree=sum(r['same'] for r in data),outlets=sorted(set(tuple(r['regional_terminal']) for r in data)))
old=E/'regional67'
save('comparison.json',dict(old=check('old',old/'build_r1/out',read(D/'trace_r1/out/routes.json'),read(old/'pair_r1/out/locked.json'),3552),fresh=check('fresh',D/'build_r1/out',read(D/'verify_r2/out/routes.json'),max(read(D/'choice_r1/out/options.json'),key=lambda t:t['count']),3648)))
