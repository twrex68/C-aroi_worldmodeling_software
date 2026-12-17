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



info={}
for k in ['West','Northeast','East']:
    with np.load(D/'join_r3/out'/(k+'.npz')) as f:
        z=f['height'];channel=f['channel'];ex=f['extension']
    with np.load(D/'patch_r3/out'/(k+'.npz')) as f:p=f['path']+150
    y,x=p[0]
    h,w=z.shape
    off=[]
    n=0
    while 0<y<h-1 and 0<x<w-1:
        values=[((z[y,x]-z[y+a,x+b])/np.hypot(a,b),a,b) for a in (-1,0,1) for b in (-1,0,1) if a or b]
        s,a,b=max(values,key=lambda t:t[0])
        assert s>0
        y+=a;x+=b;n+=1
        if not channel[y,x]:off.append(n)
    yy,xx=divmod(int(ex[-1]),w)
    info[k]=dict(offset_m=float(np.hypot(y-yy,x-xx)*80),delta_m=float(z[y,x]-z[yy,xx]),off_channel=len(off),first_off_step=int(off[0]) if off else None,final_step=n)
save('offsets.json',info)
