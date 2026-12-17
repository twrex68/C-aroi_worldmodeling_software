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
from shared_valley import solve
c=np.ones((9,13));c[:,6]=np.inf;c[4,6]=1.
starts={14:50.,92:40.};goal=63
c.flat[[14,92,63]]=np.inf
orig=c.copy()
p,h=solve(c,starts,goal,10.)
assert 58 in set(p[14])&set(p[92]) and h[goal]==10. and np.array_equal(c,orig)
assert solve(c,dict(reversed(list(starts.items()))),goal,10.)==(p,h)
def reject(c,s,t,z,msg):
    try:solve(c,s,t,z)
    except ValueError as e:assert msg in str(e)
    else:raise AssertionError(msg)
reject(c,starts,goal,40.,'no head')
c[4,6]=np.inf
reject(c,starts,goal,10.,'unreachable')
c=np.full((5,8),np.inf);c[2,1:6]=1
reject(c,{16:10.,19:8.},22,4.,'unreachable')
reject(np.full((3,4),np.inf),{3:9.},4,8.,'unreachable')
# One outward leg, one exterior return, one inward leg, with no crop shortcuts.
c=np.ones((7,9));idx=np.indices(c.shape)[1]
s=[19,21,48,46]
path=[]
for k,(a,b) in enumerate(zip(s,s[1:])):
    u=np.where(idx>3 if k==1 else idx<3,c,np.inf)
    q,_=solve(u,{a:12.-k},b,11.-k)
    path.extend(q[a][:-1])
path.append(s[-1])
assert [u for u in path if u%9==3]==s[1:3] and max(u%9 for u in path)>3
save('tests.json',dict(merge=p,ordered_return=path,passed=True,checks=['fixed starts','one trunk','permutation','no head','blocked','no source transit','no wrap','return']))
