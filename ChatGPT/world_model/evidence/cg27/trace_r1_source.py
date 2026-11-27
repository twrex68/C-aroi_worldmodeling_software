"""Follow the drawn drain starting at the target cells and identify every adjoining water body."""
import argparse
from pathlib import Path
import json
import os
from collections import Counter
from scipy import ndimage
import numpy as np
from world_model.obligations import declared
from world_model.lp_district_window import INPUTS
from world_model.lp_terrain_bindings import checked_sha
from probe import CONTACTS, CONTACT_SHA, PROFILES,source
from world_model.safe_io import load_json
from cearoi_native_geom_v1 import NativeTransform

WHOLE=[0,0,7572,8192]
def load():
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',WHOLE,root=root)
    part=root/INPUTS['partition'][0]
    checked_sha(part,INPUTS['partition'][1])
    with np.load(part,allow_pickle=False) as f:
        cls=f['cls']
        lake=f['lake_id']
    checked_sha(CONTACTS,CONTACT_SHA)
    contacts=load_json(CONTACTS)['contacts']
    targets={tuple(r['contact_yx']) for r in contacts if not r['outlet'] and r['marine_water_stage_m'] is None}
    seeds=np.zeros(cls.shape,bool)
    for k in targets:seeds[k]=True
    active=ndimage.binary_propagation(seeds,mask=cls==3)
    pts=np.argwhere(active)
    top,left=pts.min(axis=0)-1
    bottom,right=pts.max(axis=0)+2
    assert 0<=top<bottom<=cls.shape[0] and 0<=left<right<=cls.shape[1]
    box=[int(top),int(left),int(bottom),int(right)]
    slices=np.s_[top:bottom,left:right]
    group=active[slices].copy()
    cls=cls[slices].copy()
    lake=lake[slices].copy()
    assert ndimage.label(group)[1]==1
    profiles=[]
    for ref in PROFILES:
        meta,path=source(ref)
        with np.load(path,allow_pickle=False) as f:
            profiles.append(f['outlet_2'])
    tp=root/meta['transform']['path'];checked_sha(tp,meta['transform']['sha256'])
    return box,group,cls,lake,profiles,targets,NativeTransform.from_json(tp)


def main(out):
    box,group,cls,lake,profiles,targets,tf=load()
    rim=ndimage.binary_dilation(group) & ~group
    near=np.argwhere(rim & np.isin(cls,[0,1,2]))
    points={(int(row[0]),int(row[1])) for row in profiles[0]}
    here={tuple(p) for p in np.argwhere(group)+box[:2]}
    border={tuple(p) for p in np.argwhere(rim)+box[:2]}
    report=dict(box=box,cells=int(group.sum()),boundary_classes=dict(Counter(map(int,cls[rim]))),
        boundary_lake_ids=dict(Counter(map(int,lake[rim & (cls==2)]))),intersect_trunk=sorted([list(map(int,k)) for k in here&points]),near_trunk=sorted([list(map(int,k)) for k in border&points]),
        adjacent_water=[[*list(map(int,p+box[:2])),int(cls[tuple(p)]),int(lake[tuple(p)])] for p in near])
    out.mkdir(parents=True,exist_ok=True)
    (out/'TRACE.json').write_text(json.dumps(report,indent=1)+'\n',encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);args,_=p.parse_known_args()
    main(args.out)
