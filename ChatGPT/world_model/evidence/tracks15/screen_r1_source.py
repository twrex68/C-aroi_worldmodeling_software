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
import hashlib,math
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
records=[]
systems={}
marks=[]
def write(name,rows):
    with (out/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
for e in old['edges']:
    key='R'+e['system_id'][-2:]
    line=e['native_yx']
    if e['id']==fix['edge_id']:line=fix['full_edge_native_yx']
    p=dense(line)
    if e['flow']['downstream_node']==e['from_node']:p=p[::-1]
    d=tree.query(p)[0]
    rawd=alltree.query(p)[0]
    systems.setdefault(key,[]).append(d)
    peak=int(d.argmax())
    y,x=np.rint(p[peak]).astype(int)
    marks.append([key,e['id'],int(y),int(x),round(float(d.max()),1)])
    records.append(dict(system=key,edge=e['id'],up=e['flow']['upstream_node'],down=e['flow']['downstream_node'],samples=len(d),p50_px=round(np.median(d),1),p90_px=round(np.percentile(d,90),1),max_px=round(d.max(),1),near8_pct=round(100*(d<=8).mean(),1),near16_pct=round(100*(d<=16).mean(),1),near32_pct=round(100*(d<=32).mean(),1),raw_near16_pct=round(100*(rawd<=16).mean(),1),up_gap_px=round(d[0],1),down_gap_px=round(d[-1],1),max_y=y,max_x=x))
assert len(records)==19 and len(systems)==7
write('Edges.csv',records)
roll=[]
for k,v in sorted(systems.items()):
    d=np.concatenate(v)
    roll.append(dict(system=k,edges=len(v),samples=len(d),p50_px=round(np.median(d),1),p90_px=round(np.percentile(d,90),1),near8_pct=round(100*(d<=8).mean(),1),near16_pct=round(100*(d<=16).mean(),1),near32_pct=round(100*(d<=32).mean(),1)))
write('Systems.csv',roll)
basins=[]
for row in doc['basins']:
    d,j=tree.query((row['y'],row['x']))
    basins.append(dict(**row,nearest_ink_px=round(d,1),ink_y=round(pts[j,0]),ink_x=round(pts[j,1])))
write('Basin-screen.csv',basins)
idx=np.array(Image.open(B/'Index.png'))
yx=np.rint(pts/2).astype(int)
hits=idx[tuple(yx.T)]
trans=[]
for i,row in enumerate(doc['districts'],1):
    t=pts[hits==i]
    if len(t) or row['rivers']:
        trans.append(dict(district=row['district'],old_systems=row['rivers'],source_pixels=len(t),basins=row['basin_origins'],terrain=row['terrain'],bbox_yx=(np.r_[t.min(0),t.max(0)].round().astype(int).tolist() if len(t) else [])))
write('District-crossings.csv',trans)
c=np.load(RF/'partition_20260924_v17d_lp/lp_partition.npz')['cls']
labels,count=nd.label(m,np.ones((3,3)))
native=np.rint(pts).astype(int)
classes=c[tuple(native.T)]
touch=[]
for i,sl in enumerate(nd.find_objects(labels),1):
    a,b=sl
    sel=labels[sl]==i
    sy,sx=np.where(sel)
    p=np.linalg.solve(mat[:,:2],np.stack((sx+b.start,sy+a.start))-mat[:,2,None])[::-1].T*2
    touch.append(dict(fragment=i,points=len(p),bbox=np.r_[p.min(0),p.max(0)].round(1).tolist(),districts=sorted(set(int(x) for x in idx[tuple(np.rint(p/2).astype(int).T)] if x))))
save('fragments.json',touch)
ranges=np.load(RF/'ranges_20260918_v3/lp_ranges.npz')['range_id']
rcheck={}
for i in (10,13):
    y,x=np.where(ranges==i)
    rcheck[str(i)]=dict(districts=list(map(int,np.unique(idx[y//2,x//2]))),bbox=list(map(int,[y.min(),x.min(),y.max(),x.max()])))
save('summary.json',dict(registration=reg['shore_error_source_px_p50_p90_p95_p99'],fragment_count=count,raw_points=int(raw.sum()),filtered_points=len(pts),largest_gaps=sorted(marks,key=lambda r:-r[-1])[:8],ranges=rcheck,points_on_partition_water=int((classes<4).sum()),prior_only=[r['district'] for r in trans if not r['source_pixels']],new_only=[r['district'] for r in trans if not r['old_systems']]))
def walk(o):
    if isinstance(o,dict):
        if 'id' in o and 'assets' in o:yield o
        for v in o.values():yield from walk(v)
    elif isinstance(o,list):
        for v in o:yield from walk(v)
assets=[]
for item in walk(read(W/'profiles/lp_production_manifest_v5.json')['reference_banks']):
    if item['id'] not in ['kansas_west','campina_cordoba','iowa','nebraska_loess','campina_guadalete']:continue
    for ref in item['assets']:
        f=next((root/ref['path'] for root in [W.parents[1],R] if (root/ref['path']).is_file()),None)
        a=dict(id=item['id'],path=ref['path'],present=bool(f),matches=False)
        if f:
            a['matches']=hashlib.sha256(f.read_bytes()).hexdigest()==ref['sha256']
            if a['matches'] and f.suffix=='.npz':
                with np.load(f) as z:a['keys']=z.files[:20]
        assets.append(a)
save('assets.json',assets)
