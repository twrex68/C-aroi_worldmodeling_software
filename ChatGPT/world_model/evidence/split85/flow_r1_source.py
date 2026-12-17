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


from scipy.optimize import brentq
F=E/'falls84'
ctrl=read(F/'verify_r2/out/checks.json')
slopes=np.array([(ctrl[k]['start']-ctrl[k]['end'])/(1000*ctrl[k]['length_km']) for k in ['West','sea']])
Q=np.geomspace(1,5000,41)
Q=np.unique(np.r_[Q,5,10,25,50,100,250,500,1000,2000,5000])
# Steady trapezoidal section, SI. Energy plane above the sea branch inlet.
def rating(y,B,n,S):
    area=y*(B+2*y)
    R=area/(B+2*y*np.sqrt(5))
    v=R**(2/3)*np.sqrt(S)/n
    return area*v,y+v*v/(2*9.81)
def solve(width,rough,offset,slope):
    def branch(e,i):
        h=e-(offset if i==0 else 0.)
        if h<=0:return (0.,0.)
        f=lambda y:rating(y,width[i],rough[i],slope[i])
        y=brentq(lambda y:f(y)[1]-h,0,h)
        return f(y)[0],y
    def arms(e):return [branch(e,i) for i in range(2)]
    def total(e):return sum(q for q,y in arms(e))
    threshold=total(max(0.,offset))
    for q in Q:
        e=brentq(lambda h:total(h)-q,min(0.,offset),100)
        (w,y),(s,u)=arms(e)
        assert abs(w+s-q)<1.e-7 and ((w>0 and s>0)==(q>threshold))
        yield [offset,q,e,w,s,w/q,y,u,threshold]
rows=[]
for family,width,rough,scale in [('trial',[45,90],[.035,.035],[1,1]),('equal',[60,60],[.035,.035],[1,1]),('resistant',[30,110],[.05,.03],[.5,1.5]),('open',[70,80],[.03,.045],[1.5,.5])]:
    for offset in [-1,-.5,-.25,0,.25,.5,1]:
        rows.extend([[family]+row for row in solve(width,rough,offset,slopes*scale)])
with (out/'run.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['case','west_minus_sea_bed_m','inflow','head_m','west','sea','west_share','west_depth_m','sea_depth_m','both_above_m3s']);w.writerows(rows)
save('results.json',dict(count=len(rows),nQ=len(Q),slopes=slopes.tolist(),max_balance=max(abs(r[2]-r[4]-r[5]) for r in rows),thresholds={r[1]:r[-1] for r in rows if r[0]=='trial'},examples=[r for r in rows if r[0]=='trial' and r[1]==0 and r[2] in [1,10,100,1000,5000]],share={k:[min(r[6] for r in rows if r[0]==k and not r[1]),max(r[6] for r in rows if r[0]==k and not r[1])] for k in set(r[0] for r in rows)}))
