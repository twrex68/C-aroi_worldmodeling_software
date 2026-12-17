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
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from PIL import Image,ImageDraw,ImageFont
import hashlib
for r in csv.DictReader((D/'inputs15.csv').open(encoding='utf-8-sig')):
    with open(r['Path'],'rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==r['Hash'].lower()
a=D.parent/'atlas14/ink_r1/out'
raw=np.load(a/'observations.npz')
M=np.array(read(a/'registration.json')['map_xy1_to_source_xy'])
im=np.asarray(Image.open(W/'obligations/records/lp_authored_rivers_20261215/author_map.png').convert('RGB'))
r,g,b=im.transpose(2,0,1)
ink=(r<90)&(g>=160)&(g<=170)&(b>=98)&(b<=136)
assert np.array_equal(ink,raw['source_unfiltered'])
water=(b>190)&(r<120)&(g>145)
cls=np.load(RF/'partition_20260924_v17d_lp/lp_partition.npz')['cls']
blocks=np.load(RF/'districts_20260920_v9/lp_districts.npz')['instance']
def native(y,x):return np.linalg.solve(M[:,:2],np.array([x,y])-M[:,2,None])[::-1].T*2
def lookup(t):
    y,x=np.rint(t).astype(int).T
    own=blocks[y//96,x//96].copy()
    own[cls[y,x]<4]=0
    return own
labels,n=nd.label(raw['source_mask'],np.ones((3,3)))
assert n==284
y,x=np.where(labels>0)
t=native(y,x);ids=lookup(t)
pieces=labels[y,x]
both=sorted(set(pieces[ids==15]) & set(pieces[ids==31]))
assert len(both)==1
j=int(both[0])
sel=pieces==j
p=np.stack([y[sel],x[sel]],1)
dt=t[sel]
dct=ids[sel]
edges=[]
for i,k in cKDTree(p).query_pairs(1.415):
    if {dct[i],dct[k]}=={15,31}:
        aa,bb=dt[i],dt[k]
        s=np.linspace(aa,bb,80)
        tests=lookup(s)
        if set(tests)=={15,31}:
            edges.append(s[np.flatnonzero(np.diff(tests))[0]+1])
assert edges
cross=np.median(edges,axis=0)
sy,sx=np.rint((M@np.r_[cross[::-1]/2,1])[::-1]).astype(int)
box=np.s_[sy-410:sy+510,sx-580:sx+380]
q=im[box].astype(float)
# Measure anti-aliased pixels along the line between the measured background and dark green near the crossing.
v=np.array([40,164,136])-np.array([109,170,86])
delta=q-[109,170,86]
frac=(delta@v)/(v@v)
res=np.linalg.norm(delta-frac[:,:,None]*v,axis=-1)
sensitivity=[]
for name,mask in [('source',ink[box])]+[(str(th),ink[box]|((frac>=th)&(res<4))) for th in [.5,.3,.15]]:
    cc,_=nd.label(mask,np.ones((3,3)))
    k=cc[tuple((p-[sy-410,sx-580]).T)]
    k=int(np.bincount(k[k>0]).argmax())
    sel=cc==k
    yy,xx=np.where(sel)
    pp=native(yy+sy-410,xx+sx-580)
    own=lookup(pp)
    near=nd.distance_transform_edt(~water[box])
    sensitivity.append(dict(test=name,pixels=int(sel.sum()),bbox=np.r_[pp.min(0),pp.max(0)].round(2).tolist(),districts=list(map(int,np.unique(own))),hits_window_edge=bool(sel[[0,-1]].any() or sel[:,[0,-1]].any()),source_water_gap_px=float(near[sel].min()),partition_water_pixels=int((own==0).sum()),old_pieces=[int(l) for l in np.unique(labels[box][sel]) if l]))
    if name=='0.3':
        candidate=sel.copy()
        shiftcheck=[]
        for oy in (-10,0,10):
            for ox in (-10,0,10):
                test=lookup(pp+[oy,ox])
                shiftcheck.append([oy,ox,int((test==15).sum()),int((test==31).sum())])
        mouth=int(np.argmin(near[sel]))
        save('candidate.json',dict(near_water_native_yx=pp[mouth].tolist(),shift=shiftcheck,other_districts=sorted(map(int,np.unique(own))),bounds=np.r_[pp.min(0),pp.max(0)].tolist()))
        np.savez_compressed(out/'observations.npz',source_yx=np.stack((yy+sy-410,xx+sx-580),1),native_yx=pp,original_mask=ink[box][sel])
nearby=[]
for other in sorted(set(pieces[(np.abs(t[:,0]-cross[0])<850)&(np.abs(t[:,1]-cross[1])<850)])):
    m=pieces==other
    if other==j:continue
    minimum,where=cKDTree(p).query(np.stack([y[m],x[m]],1))
    if minimum.min()<90:nearby.append([int(other),round(float(minimum.min()),2)])
shift=[]
for dy in (-10,0,10):
    for dx in (-10,0,10):
        off=dt+[dy,dx]
        pts2=lookup(off)
        shift.append([dy,dx,int((pts2==15).sum()),int((pts2==31).sum())])
save('crossing.json',dict(piece=j,edges=len(edges),midpoint=cross.tolist(),extent=[np.min(edges,axis=0).tolist(),np.max(edges,axis=0).tolist()],samples_by_district={str(i):int((dct==i).sum()) for i in np.unique(dct)},nearest=nearby,sensitivity=sensitivity,shift=shift))
# Render observation classes on a geographic grid, leaving unobserved gaps visible.
yy,xx=np.indices(candidate.shape)
pos=native(yy.ravel()+sy-410,xx.ravel()+sx-580)
iy,ix=np.rint(pos).astype(int).T
disc=lookup(pos).reshape(yy.shape)
rgb=np.full((*yy.shape,3),[227,222,205],np.uint8)
rgb[disc==15]=[215,184,144];rgb[disc==31]=[212,225,175];rgb[(cls[iy,ix]<4).reshape(yy.shape)]=[158,204,228]
rgb[(nd.maximum_filter(disc,2)!=nd.minimum_filter(disc,2))&(disc!=0)]=[130,129,120]
rgb[ink[box]]=[19,64,128]
rgb[candidate&~ink[box]]=[185,48,89]
page=Image.new('RGB',(960,1060),'#fffdf5');page.paste(Image.fromarray(rgb),(0,82));pen=ImageDraw.Draw(page)
def note(x,y,t,n=19):pen.text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',n),fill='#18374a',anchor='lt')
note(25,15,'LP   /   E015 plateau to E031 plain',29)
note(25,53,'NORTH UP     •     Blue   original extraction      /      Berry   additional colour evidence',17)
pen.ellipse((562,474,598,510),outline='#b22826',width=3)
note(25,1024,'Ring    observed crossing      •      Source pixels show location only. Flow and width remain open.',17)
page.save(out/'Corridor.png')
