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

from world_model.evidence.e024rake47.survey import drainage,paths
from world_model.lp_level_plain_bindings import AcceptedPlains
from cearoi_native_geom_v1 import NativeTransform
from functools import lru_cache
checked=lru_cache(None)(checked)
records=[]
for entry in read(D/"OBLIGATIONS.json")["regions"]:
    box=entry["bbox"]
    declared.require_inside("lp",box,root=R)
    by,bx=box[0]//96,box[1]//96
    top,left,bottom,right=box
    sl=np.s_[top:bottom,left:right]
    src=read(E/'rc21/bind_r1/out/C2.json')['sources']
    def source(k):return checked(R/src[k]['path'],src[k]['sha256'])
    with np.load(source('blocks')) as f: district=int(f['instance'][by,bx])
    assert district==19
    row=next(r for r in read(checked(E/'bd27/blocks_r1/out/BLOCK_BINDINGS.json','cb7357fdccf97689d9e9df5eae0ba1ed3d29167b7e35616224e7216cd9979d29'))['rows'] if r[:2]==[by,bx])
    assert row[2:4]==['LP-E019','D09'] and row[20]=='A1 rolling' and row[7]==[[0,9216]] and not any(row[k] for k in (10,11,12,13,14,15,16,21))
    level,_=AcceptedPlains().window(box)
    z=np.load(source('parent'),mmap_mode='r')[sl].astype(float)
    with np.load(source('partition')) as f:land=f['cls'][sl]
    with np.load(RF/'ranges_20260918_v3/lp_ranges.npz') as f:ranges=f['range_id'][sl]
    valid=(land>=4)&(z>0)&(ranges==0)
    for m in level.values():valid&=~m
    A=E/'atlas14/ink_r1/out'
    M=np.array(read(A/'registration.json')['map_xy1_to_source_xy'])
    cloud={}
    with np.load(A/'observations.npz') as obs:
        for key in ('source_mask','source_unfiltered'):
            y,x=np.where(obs[key])
            cloud[key]=np.linalg.solve(M[:,:2],np.array([x,y])-M[:,2,None])[::-1].T*2
    doc=read(checked(E/'ms27/network_r2/out/MEGA_RIVERS.json','5f0bdfbcc3e7d423b900fbdca198a6c1cb2e47a7d372e0300b8fc72f2949fcf5'))
    cloud['D112']=np.vstack([np.linspace(a,b,2+int(np.linalg.norm(np.subtract(b,a)))) for e in doc['edges'] for a,b in zip(e['native_yx'],e['native_yx'][1:])])
    dist={}
    for k,pts in cloud.items():
        local=pts-box[:2]
        dist[k]=float(np.max(abs(local-47.5),axis=1).min()-47.5)
        for y,x in np.rint(local[np.max(abs(local-47.5),axis=1)<79]).astype(int):
            valid[max(0,y-30):y+31,max(0,x-30):x+31]=False
    summary=dict(district=district,eligible=int(valid.sum()),classes=np.unique(land).tolist(),distance_to_block=dist,box=box)
    tr=NativeTransform.from_json(checked(RF/'c1/refit_drymatched_20260918/lp/candidate_transform.json','c1a587a302b455bed745782a77c9c60e351343d1ccc171893a08de6f600ecf7d'))
    rec=drainage(z)
    area,_=paths(z,rec,valid)

    options=[]
    for y,x in np.argwhere(nd.minimum_filter(valid,41,mode='constant',cval=0)):
        u=y*96+x
        if not 40<=area[u]<=400:continue
        span=float(np.ptp(z[y-18:y+19,x-18:x+19]))
        if not 30<span<250:continue
        a,b=tr.latlon(int(y+top),int(x+left));c,d=tr.latlon(int(y+top+1),int(x+left+1))
        step=np.array([a-c,(d-b)*np.cos(np.deg2rad(a))])*183470.2327001203
        line=[int(u)]
        while rec[line[-1]]!=line[-1]:
            j=int(rec[line[-1]]);line.append(j)
            if np.max(abs((np.array(divmod(j,96))-[y,x])*step))>=32000:break
        if np.max(abs((np.array(divmod(line[-1],96))-[y,x])*step))<32000:continue
        while True:
            up=np.flatnonzero((rec==line[0])&(rec!=np.arange(rec.size)))
            if not len(up):break
            j=int(up[area[up].argmax()])
            if np.max(abs((np.array(divmod(j,96))-[y,x])*step))>=32000:break
            line.insert(0,j)
        coords=np.array(np.divmod(line,96)).T
        if not valid[tuple(coords.T)].all() or 32000/step.min()>=20:continue
        if np.linalg.norm(np.diff(coords,axis=0)*step,axis=1).sum()<40000:continue
        options.append(dict(center=[int(y+top),int(x+left)],line=line,span=span,count=int(area[u]),step=step.tolist()))
    options.sort(key=lambda t:(abs(t['count']-150),t['center']))
    summary['options']=len(options)
    records.append(summary)
    save("screening.json",records)
    if options:
        save("locked.json",dict(box=box,site=options[0]))
        break
