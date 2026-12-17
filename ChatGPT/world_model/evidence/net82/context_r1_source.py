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

img=Image.open(checked(R/auth['source'],auth['sha256']))
for label,box in dict(east=(3480,1390,4240,1950),lakes=(1980,730,3430,1540),ne=(4090,1080,4600,1580),gap=(2760,1890,3030,2220),mouth=(3640,2420,3770,2560)).items():img.crop(box).save(out/(label+'.png'))
with np.load(D/'survey_r1/out/source.npz') as f:wc=f['wc'];lbl=f['lbl']
src=read(E/'rc21/bind_r1/out/C2.json')['sources']['partition']
M=np.array(read(rec/'lp_authored_rivers_20261215/registration.json')['map_xy1_to_source_xy'])
with np.load(checked(R/src['path'],src['sha256'])) as f:
    cls=f['cls'];lakes=f['lake_id']
rows={}
for k in [1,29,32,50,71]:
    y,x=np.where(wc==k)
    x,y=np.rint(2*np.linalg.solve(M[:,:2],np.array([x[::8],y[::8]])-M[:,2,None])).astype(int)
    ok=(y>=0)&(y<cls.shape[0])&(x>=0)&(x<cls.shape[1])
    x=x[ok];y=y[ok]
    rows[k]=dict(cls=np.bincount(cls[y,x].astype(int)).tolist(),lakes=np.unique(lakes[y,x]).tolist())
save('overlap.json',rows)
