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


from corridor import constrain,RADIUS_KM
from cearoi_native_geom_v1 import NativeTransform
for box in read(D/'vector.json')['regions']:declared.require_inside('lp',box['bbox'],root=R)
tr=NativeTransform.from_json(checked(RF/'c1/refit_drymatched_20260918/lp/candidate_transform.json','c1a587a302b455bed745782a77c9c60e351343d1ccc171893a08de6f600ecf7d'))
rec=W/'obligations/records'
limits=read(rec/'river_migration_20261216/limits.json')
old=read(checked(E/'ms27/network_r2/out/MEGA_RIVERS.json','5f0bdfbcc3e7d423b900fbdca198a6c1cb2e47a7d372e0300b8fc72f2949fcf5'))
r=read(rec/'lp_r06_20261215/OUTLET.json')
lines={v['id']:v['native_yx'] for v in old['edges'] if v['id']!=r['retired']}
assert set(lines)==set(r['unchanged'])
lines[r['edge']]=r['native_yx']
report={}
for key,xy in lines.items():
    pts=np.array(xy)
    pts=pts[np.r_[True,np.any(np.diff(pts,axis=0)!=0,axis=1)]]
    a=np.column_stack(tr.latlon(*pts.T))
    t=np.linspace(0,1,len(a))
    proposed=a.copy()
    for _ in range(3):
        proposed,stats=constrain(a,proposed+np.column_stack((.24*np.sin(t*45),.4*np.cos(t*34))),limits,[len(a)//2])
        d=(proposed-a)*np.pi/180*RADIUS_KM
        d[:,1]*=np.cos(np.radians(a[:,0]))
        assert abs(d[:,0]).max()<=10.000001 and abs(d[:,1]).max()<=20.000001
        assert stats['max_smoothed_fraction']<=.100001
        assert not d[[0,len(a)//2,-1]].any()
    report[key]=dict(stations=len(a),**stats)
save('audit.json',report)
