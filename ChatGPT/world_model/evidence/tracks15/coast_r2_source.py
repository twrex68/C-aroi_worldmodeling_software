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
from world_model.lp_district_window import INPUTS
import hashlib
prior=read(D/'land_r3/out/contacts.json')
def check(path,digest):
    assert hashlib.sha256(path.read_bytes()).hexdigest()==digest,path
    return path
def load(name,key):
    path,digest=INPUTS[name]
    return np.load(check(R/path,digest))[key]
c=load('partition','cls')
lake=load('partition','lake_id')
fjord=load('fjord_district','lp')!=0
blocks=np.load(check(RF/'districts_20260920_v9/lp_districts.npz',prior['inputs']['lp_districts.npz']))['instance']
inventory=RF/'island_inventory_20261001_v3/inventory.json'
islands=[r for r in read(inventory)['islands'] if r['sheet']=='lp']
dry=(c>=4)&(lake==0)
ocean=c==0
assert int((c==1).sum())==67382 and len(islands)==264
eight=np.ones((3,3),bool)
labels,n=nd.label(dry,eight)
sizes=np.bincount(labels.ravel())
main=int(np.argmax(sizes[1:])+1)
objects=nd.find_objects(labels)
lookup={(tuple(r['bbox_yxyx']),r['px']):r['gazetteer_id'] or ('body-'+str(r['body'])) for r in islands}
def body(k):
    if k==main:return 'mainland'
    if not k:return 'unresolved'
    y,x=objects[k-1]
    return lookup.get(((y.start,x.start,y.stop,x.stop),sizes[k]),'unresolved')
shore=(c>=4)&nd.binary_dilation(ocean)
from scipy.spatial import cKDTree
from scipy import ndimage as nd
from PIL import Image,ImageDraw
A=D.parent/'atlas14'
B=A/'build_r2/out'
doc=read(B/'Review.json')
old=read(D.parent/'ms27/network_r2/out/MEGA_RIVERS.json')
fix=read(D.parent/'mr27/riftpath_r1/out/RIFT_CORRIDOR.json')
reg=read(A/'ink_r1/out/registration.json')
obs=np.load(A/'ink_r1/out/observations.npz')
m=obs['source_mask']
raw=obs['source_unfiltered']
mat=np.array(reg['map_xy1_to_source_xy'])
def inverse(mask):
    y,x=np.where(mask)
    return (np.linalg.solve(mat[:,:2],np.array([x,y])-mat[:,2,None])[::-1].T*2)
pts=inverse(m)
tree=cKDTree(pts)
alltree=cKDTree(inverse(raw))
def dense(line):
    p=np.array(line,float)
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    l=np.linspace(0,d[-1],max(2,int(d[-1])+1))
    return np.column_stack([np.interp(l,d,v) for v in p.T])

oldtree=cKDTree(np.vstack([dense(e['native_yx']) for e in old['edges'] if e['id']!='ink-10-e01']+[np.load(D/'lake_r1/out/Trace.npz')['native_yx']]))
wettree=cKDTree(np.argwhere(np.isin(c,[1,2,3])|(lake>0)))
result={}
for key in [49,50,12,17,16,18,42,43,46,33,34]:
    name=f'LP-E{key:03d}'
    yy,xx=np.where(blocks==key)
    top,left=96*yy.min()-30,96*xx.min()-30
    top,left=max(0,top),max(0,left)
    sl=np.s_[top:96*(yy.max()+1)+30,left:96*(xx.max()+1)+30]
    ys,xs=np.where(shore[sl])
    y,x=ys+top,xs+left
    use=(y<blocks.shape[0]*96)&(x<blocks.shape[1]*96)
    y,x=y[use],x[use]
    keep=blocks[y//96,x//96]==key
    y,x=y[keep],x[keep]
    assert len(y)==prior['districts'][name]['ocean']
    ids=labels[y,x]
    district=fjord[y,x]
    near=np.isin(c[sl],[1,2,3])|(lake[sl]>0)
    # A conservative proximity screen, not a complete inventory of protected seals.
    water=nd.binary_dilation(near,eight)[y-top,x-left]
    def count(mask):return int(np.count_nonzero(mask))
    rays=np.zeros(len(y),int)
    table={}
    for t in [8,24,48]:
        rays.fill(0)
        for dy,dx in [(1,0),(0,1),(-1,0),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]:
            ok=np.ones(len(y),bool)
            for i in range(1,t+1):
                a,b=y+i*dy,x+i*dx
                ok&=(a>=0)&(b>=0)&(a<c.shape[0])&(b<c.shape[1])
                ok[ok]=ocean[a[ok],b[ok]]
            rays+=ok
        openwater=rays>=3
        if t==24:assert count(openwater)==prior['districts'][name]['open3']
        test=openwater&~water&~district&(ids==main)
        m=np.zeros(near.shape,bool)
        m[y[test]-top,x[test]-left]=1
        lab,_=nd.label(m,eight)
        groups=sorted(map(int,np.bincount(lab.ravel())[1:]),reverse=True)
        assert sum(groups)==count(test)
        table[str(t)]=dict(open=count(openwater),outside_mainland_screen=count(test),largest_group=groups[0] if groups else 0)
    result[name]=dict(ocean=len(y),fjord_district=count(district),near_other_water=count(water),mainland=count(ids==main),islands=[dict(id=body(k),shore=count(ids==k)) for k in np.unique(ids) if k!=main],outside_mainland=count(~water&~district&(ids==main)),sensitivity=table)
    if key in (16,17,18):
        # At the longest test distance every passing cell also passes both shorter tests.
        runs=[]
        for group in range(1,int(lab.max())+1):
            gy,gx=np.where(lab==group)
            if len(gy)<2: continue
            coords=np.column_stack((gy+top,gx+left))
            center=coords[np.argmin(np.linalg.norm(coords-np.mean(coords,axis=0),axis=1))]
            runs.append(dict(n=len(gy),focus=center.tolist(),points=coords.tolist(),ink=float(alltree.query(coords)[0].min()),earlier=float(oldtree.query(coords)[0].min()),channel=float(wettree.query(coords)[0].min())))
        chosen=max(runs,key=lambda r:(r['n'],min(r['ink'],r['earlier'],r['channel'])))
        assert chosen['n']==groups[0]
        assert all(district==key for district in [blocks[a//96,b//96] for a,b in chosen['points']])
        result[name]['review']=chosen

for key,v in read(D/'coast_r1/out/coast.json')['districts'].items():assert all(result[key][k]==val for k,val in v.items())
save('coast.json',dict(method='outside_mainland means mainland shore outside R122 and away from neighbouring non-ocean water. No clearance for cliffs. Counts are native cells, not lengths.',sources=INPUTS,inventory_sha256=hashlib.sha256(inventory.read_bytes()).hexdigest(),districts=result))


