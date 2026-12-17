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
rgb=np.asarray(Image.open(checked(R/auth['source'],auth['sha256'])).convert('RGB'))
r,g,b=rgb.transpose(2,0,1)
water=(b>180)&(g>145)&(r<120)
ink=(r<100)&(g>=155)&(g<=170)&(b>=91)&(b<=155)&~water
hood=np.ones((3,3),bool)
lbl,n=nd.label(nd.binary_closing(ink,hood)&~water,hood)
wc,_=nd.label(water,hood)
sizes=np.bincount(lbl.ravel())
ws=np.bincount(wc.ravel())
M=np.array(read(rec/'lp_authored_rivers_20261215/registration.json')['map_xy1_to_source_xy'])
t,l=np.floor(M@[1800,1700,1])[::-1].astype(int)
with np.load(E/'shore79/basin_r3/out/marked.npz') as f:prev=f['lbl']
sy,sx=prev.shape
window=np.s_[t:t+sy,l:l+sx]
mask=np.zeros_like(ink);mask[window]=True
rows={}
for k,sl in enumerate(nd.find_objects(lbl),1):
    if sizes[k]<8:continue
    a,b=sl
    crop=np.s_[max(0,a.start-4):a.stop+4,max(0,b.start-4):b.stop+4]
    touches=np.unique(wc[crop][nd.binary_dilation(lbl[crop]==k,hood,iterations=3)&water[crop]])
    rows[k]=dict(n=int(sizes[k]),box=[a.start,b.start,a.stop,b.stop],in_crop=int((mask[sl]&(lbl[sl]==k)).sum()),water=[[int(v),int(ws[v])] for v in touches])
save('inventory.json',dict(components=rows,ink=int(ink.sum()),inside=int(ink[window].sum()),origin=[int(t),int(l)],lake=int(wc[2540,3160]),biggest=np.argsort(ws)[-12:].tolist()))
np.savez_compressed(out/'source.npz',lbl=lbl,wc=wc,ink=ink)
