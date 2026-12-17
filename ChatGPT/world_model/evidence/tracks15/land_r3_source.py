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
files=[RF/'partition_20260924_v17d_lp/lp_partition.npz',RF/'districts_20260920_v9/lp_districts.npz',RF/'ranges_20260918_v3/lp_ranges.npz',W/'obligations/records/landforms_20261215/landforms.json',W/'obligations/records/lp_mountains_20261215/range-check.json']
inputs={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
part=np.load(files[0])
c=part['cls']
lake=part['lake_id']
blocks=np.load(files[1])['instance']
ranges=np.load(files[2])['range_id']
features=read(files[3])['features']
assert c.shape==ranges.shape==lake.shape==(7572,8192)
assert len(features)==14
dry=c>=4
district=np.zeros(c.shape,dtype=blocks.dtype)
district[:blocks.shape[0]*96,:blocks.shape[1]*96]=blocks.repeat(96,axis=0).repeat(96,axis=1)
coast=dry&nd.binary_dilation(c==0)
lakeside=dry&nd.binary_dilation(c==2)
def freq(m):
    a,b=np.unique(m,return_counts=True)
    return {str(int(k)):int(v) for k,v in zip(a,b) if k}
def rays(y,x):
    count=np.zeros(len(y),np.uint8)
    for dy,dx in ((1,0),(0,1),(-1,0),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
        ok=np.ones(len(y),bool)
        for i in range(1,25):
            yy=y+i*dy;xx=x+i*dx
            ok&=(yy>=0)&(xx>=0)&(yy<c.shape[0])&(xx<c.shape[1])
            ok[ok]=c[yy[ok],xx[ok]]==0
        count+=ok
    return count
result={}
for k in sorted(set(t for f in features for t in f['districts'])):
    key=int(k[-3:])
    yy,xx=np.where(blocks==key)
    assert len(yy)>0
    win=np.s_[yy.min()*96:(yy.max()+1)*96,xx.min()*96:(xx.max()+1)*96]
    m=(district[win]==key)&dry[win]
    y,x=np.where(m&coast[win])
    y+=yy.min()*96;x+=xx.min()*96
    assert np.all(district[y,x]==key)
    ray=rays(y,x)
    ls=m&lakeside[win]
    result[k]=dict(dry=int(m.sum()),ocean=len(y),lake=int(ls.sum()),open3=int((ray>=3).sum()),ranges=freq(ranges[win][m]))
for field,mask in [('ocean',coast),('lake',lakeside)]:
    totals=freq(district[mask])
    assert all(v[field]==totals.get(str(int(k[-3:])),0) for k,v in result.items())
assert not result['LP-E051']['lake'] and result['LP-E039']['lake']
checks={}
for r in read(files[4])['records']:
    n=int(r['id'][1:])
    y,x=2*r['y'],2*r['x']
    checks[r['id']]=dict(marker=int(ranges[y,x]),district=int(district[y,x]),on_dry=bool(dry[y,x]))
    ry,rx=np.where(ranges==n)
    valid=dry[ry,rx]&(district[ry,rx]>0)
    v=checks[r['id']]
    v.update(samples=len(ry),dry=int(dry[ry,rx].sum()),dry_by_district=freq(district[ry[valid],rx[valid]]))
    if valid.any():
        iy,ix=ry[valid],rx[valid]
        i=np.argmin((iy-y)**2+(ix-x)**2)
        v.update(near_yx=[int(iy[i]),int(ix[i])],near_district=int(district[iy[i],ix[i]]))
        assert c[iy[i],ix[i]]>=4 and ranges[iy[i],ix[i]]==n
assert result==read(D/'land_r2/out/contacts.json')['districts']
save('contacts.json',dict(inputs=inputs,covered_shape=[v*96 for v in blocks.shape],districts=result,markers=checks,method='Count unique dry pixels with cardinal ocean or lake contact. open3 requires at least three of eight directions remaining ocean for 24 grid steps. Grid proxy only, no wave or rock inference.'))



