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
from PIL import Image,ImageDraw,ImageFont
a=D.parent/'atlas14/ink_r1/out'
M=np.array(read(a/'registration.json')['map_xy1_to_source_xy'])
im=np.asarray(Image.open(W/'obligations/records/lp_authored_rivers_20261215/author_map.png').convert('RGB'))
ink=np.load(a/'observations.npz')['source_unfiltered']
water=(im[:,:,2]>190)&(im[:,:,0]<120)&(im[:,:,1]>145)
y,x=np.load(D/'corridor_r1/out/observations.npz')['source_yx'].T
base=np.array([109,170,86])
v=np.array([40,164,136])-base
frac=np.zeros(ink.shape,np.float32)
for j in range(0,len(ink),150):
    q=im[j:j+150].astype(float)-base
    t=(q@v)/(v@v)
    frac[j:j+150]=np.where(np.linalg.norm(q-t[:,:,None]*v,axis=-1)<4,t,0)
cls=np.load(RF/'partition_20260924_v17d_lp/lp_partition.npz')['cls']
blocks=np.load(RF/'districts_20260920_v9/lp_districts.npz')['instance']

part=np.load(RF/'partition_20260924_v17d_lp/lp_partition.npz')
lake=part['lake_id']
cc,num=nd.label(ink|(frac>=.3),np.ones((3,3)))
k=int(cc[y[0],x[0]])
assert k and np.all(cc[y,x]==k)
mask=cc==k
sy,sx=np.where(mask)
pp=np.linalg.solve(M[:,:2],np.stack([sx,sy])-M[:,2,None])[::-1].T*2
iy,ix=np.rint(pp).astype(int).T
source_yx=np.stack((sy,sx),1)
assert len(pp)==2713 and np.all(cls[iy,ix]>=4)
np.savez_compressed(out/'Trace.npz',source_yx=source_yx,native_yx=pp,district=blocks[iy//96,ix//96])
with np.load(out/'Trace.npz') as z:
    assert np.max(abs((M[:,:2]@(z['native_yx'][:,::-1].T/2)+M[:,2,None])[::-1].T-z['source_yx']))<1e-7
g=read(D.parent/'ms27/network_r2/out/MEGA_RIVERS.json')
edge=next(e for e in g['edges'] if e['id']=='ink-10-e01')
old=np.array(edge['native_yx'])
if edge['flow']['downstream_node']==edge['from_node']:old=old[::-1]
def near(p):
    a,b=np.rint(p).astype(int)
    c,d=np.where(cls[a-120:a+121,b-120:b+121]<4)
    c+=a-120;d+=b-120
    j=np.argmin((p[0]-c)**2+(p[1]-d)**2)
    return dict(point=p.tolist(),water=[int(c[j]),int(d[j])],gap=float(np.hypot(p[0]-c[j],p[1]-d[j])),partition_class=int(cls[c[j],d[j]]),lake=int(lake[c[j],d[j]]))
report={'older':[near(old[0]),near(old[-1])],'observed':[near(pp[sy.argmin()]),near(pp[sy.argmax()])]}
report['changes']=[]
own=blocks[iy//96,ix//96]
from scipy.spatial import cKDTree
for i,j in cKDTree(source_yx).query_pairs(1.415):
    if own[i]!=own[j]:report['changes'].append([int(own[i]),int(own[j]),*np.mean(pp[[i,j]],axis=0).round(1).tolist()])
save('contacts.json',report)
A=D.parent/'atlas14'
B=A/'build_r2/out'
base=Image.open(B/'Base.png').convert('RGBA')
base.alpha_composite(Image.open(B/'Borders.png'))
base=base.crop((1820,1810,2770,2960)).resize((1140,1380),Image.Resampling.NEAREST)
def pos(p):return round((p[1]/2-1820)*1.2),round((p[0]/2-1810)*1.2)
line=[pos(p) for p in old]
d=ImageDraw.Draw(base)
d.line(line,'white',11,joint='curve');d.line(line,'#b34d22',6,joint='curve')
for rad,col in [(4,'white'),(2,'#074e91')]:
    for p in pp:
        u,v=pos(p);d.ellipse((u-rad,v-rad,u+rad,v+rad),col)
for u,v in [pos(pp[sy.argmin()]),pos(pp[sy.argmax()]),pos(old[0]),pos(old[-1]),pos([5279.52,5104.5])]:
    d.ellipse((u-13,v-13,u+13,v+13),outline='#5b2248',width=4)
def text(d,x,y,s,n=22):
    d.text((x,y),s,font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',n),fill='#193543',anchor='mm',stroke_width=3,stroke_fill='white')
for u,v,s in [(300,318,'E040 lake'),(595,286,'E065'),(793,405,'E024'),(664,737,'E015'),(937,1210,'E031'),(246,503,'Earlier R06'),(687,1010,'District crossing')]:
    text(d,u,v,s)
page=Image.new('RGB',(1140,1520),'#faf8ed')
page.paste(base,(0,95))
d=ImageDraw.Draw(page)
text(d,570,30,'R06 lake   /   two paths to the sea?',32)
text(d,570,72,'Rust   earlier D-112 outlet      •      Blue   December trace, direction open',21)
text(d,570,1498,'North up    •    Rings show shoreline checks and the E015–E031 crossing',20)
page.save(out/'Lake.png')
page.resize((570,760),Image.Resampling.LANCZOS).save(out/'Preview.png')
