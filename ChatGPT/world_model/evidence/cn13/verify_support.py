"""Independent summed-area, interval and row-run support verification.

Reuse check: cf13 verify_mapping_r5.py supplies retained-image readback. Shared
descriptor helpers are deliberately not imported here: direct interval ANDs,
integer summed areas and row-run union verify their support counts separately.
This bounded scratch check does not define a new measurement framework.
"""
import argparse,hashlib,json,sys,traceback
from pathlib import Path
import numpy as np
import rasterio
ap=argparse.ArgumentParser()
for k in ('root','work','out','manifest'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir()
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
R=a.root;read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
c=read(a.manifest);sr=read(R/c['support_report']);ir=read(R/c['image_report'])
sp=(R/c['support_report']).parent/'SUPPORT_MASKS.npz';assert sha(sp)==sr['support_masks_sha256']
with np.load(sp) as q:saved={k:q[k] for k in q.files}
with np.load(R/c['mapping_masks']) as q:original={k:q[k] for k in q.files}
assert sha(R/c['mapping_masks'])==sr['mapping_masks_sha256']
def complete(m,r):
    p=np.pad(m.astype(np.int64),r);s=np.pad(p,((1,0),(1,0))).cumsum(0).cumsum(1);w=2*r+1
    return s[w:,w:]-s[:-w,w:]-s[w:,:-w]+s[:-w,:-w]==w*w
def components(m):
    parent=[];weight=[];prev=[]
    def root(i):
        while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
        return i
    for row in m:
        edges=np.diff(np.r_[False,row,False].astype(np.int8));runs=list(zip(np.where(edges==1)[0],np.where(edges==-1)[0]));current=[];j=0
        for lo,hi in runs:
            i=len(parent);parent.append(i);weight.append(int(hi-lo));current.append((lo,hi,i))
            while j<len(prev) and prev[j][1]<lo:j+=1
            k=j
            while k<len(prev) and prev[k][0]<=hi:
                x,y=root(i),root(prev[k][2])
                if x!=y:parent[y]=x;weight[x]+=weight[y]
                k+=1
        prev=current
    sizes=[weight[i] for i in range(len(parent)) if root(i)==i]
    return len(sizes),max(sizes,default=0)
assert components(np.eye(3,dtype=bool))==(1,3)
checked=0
for row in sr['rows']:
    name=row['name'];m=saved[name]
    expected=original['dual_fan_candidate'] if name=='all_fan_candidate' else original['bedrock_candidate'] if name=='all_bedrock_candidate' else original['dual_fan_candidate']&(original['unit_id']==int(name.split('_')[1]))
    assert np.array_equal(m,expected) and int(m.sum())==row['cells']
    n,largest=components(m);assert n==row['components_8_connected'] and largest/400==row['largest_component_km2']
    assert int(complete(m,1).sum())==row['full_gradient_centres']
    radius=row['max_complete_square_radius_cells'];assert complete(m,radius).any() and not complete(m,radius+1).any()
    for w in row['windows']:
        radius=int(w['length_m']/100);all_centres=complete(m,radius);stride=int(w['stride_m']/50)
        chosen=np.zeros_like(m);chosen[::stride,::stride]=all_centres[::stride,::stride]
        assert int(all_centres.sum())==w['complete_centres_all_phases'] and int(chosen.sum())==w['registered_centres']
        assert np.array_equal(chosen,saved[f"{name}_window_{int(w['length_m'])}m"]);checked+=1
    for lag,pairs in row['complete_segment_pairs'].items():
        steps=int(lag)//50
        for axis,key in ((1,'x'),(0,'y')):
            arr=np.moveaxis(m,axis,-1);count=arr.shape[-1]-steps;ok=arr[...,:count].copy()
            for offset in range(1,steps+1):ok&=arr[...,offset:offset+count]
            assert int(ok.sum())==pairs[key]
with rasterio.open(R/ir['image_path']) as ds:actual=ds.read();assert list(ds.transform)[:6]==ir['transform']
assert sha(R/ir['image_path'])==ir['image_sha256'];out=np.zeros_like(actual)
left,top=int(ir['transform'][2]),int(ir['transform'][5]);h,w=ir['shape']
for tile in ir['tiles']:
    assert tile['status']=='READ' and sha(R/tile['tile_path'])==tile['tile_sha256'] and sha(R/tile['metadata_path'])==tile['metadata_sha256']
    with np.load(R/tile['tile_path']) as q:rgb,valid=q['rgb'],q['valid']
    west,south,east,north=map(int,tile['bbox']);x0=max(left,west);x1=min(left+w*4,east);y0=max(top-h*4,south);y1=min(top,north)
    dst=(slice((top-y1)//4,(top-y0)//4),slice((x0-left)//4,(x1-left)//4));src=(slice((north-y1)//4,(north-y0)//4),slice((x0-west)//4,(x1-west)//4))
    assert valid[src].all();out[:3,dst[0],dst[1]]=rgb[:,src[0],src[1]];out[3,dst[0],dst[1]]=255
assert np.array_equal(out,actual) and np.all(out[3]==255)
with rasterio.open(R/ir['raw_png_path']) as ds:assert np.array_equal(ds.read(),out)
result=dict(passed=True,support_masks_sha256=sha(sp),image_sha256=ir['image_sha256'],image_pixels_verified=h*w,
 support_masks_checked=len(sr['rows']),window_masks_checked=checked,independent_component_counts=True,independent_segment_counts=True,
 qualified_examples=0,source_masks_unchanged=True,descriptor_values_measured=False)
(a.out/'VERIFY.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
