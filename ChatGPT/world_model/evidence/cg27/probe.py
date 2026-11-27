"""Identify the receiving geometry of ungraded channel water before fitting its stages."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import sys

import numpy as np
from scipy import ndimage
from world_model.lp_district_window import grid_window, INPUTS
from world_model.lp_terrain_bindings import checked_sha
from world_model.obligations import declared
from world_model.safe_io import load_json
from cearoi_native_geom_v1 import NativeTransform

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'hc27'))
from check import source, PROFILES, MOUTH, OUTER

HALO = [2303,7103,2401,7201]
CONTACTS = HERE.parent/'hc27/contact_r1/out/CONTACTS.json'
CONTACT_SHA = 'adcb9e1c1f47b73b92a780aae2d85872bcbf72933336d6a7f361dd1584b4df31'


def inputs(root):
    declared.require_inside('lp',HALO,root=root)
    path = root/INPUTS['partition'][0]
    checked_sha(path,INPUTS['partition'][1])
    native = grid_window(path,'cls',HALO)
    checked_sha(CONTACTS,CONTACT_SHA)
    contacts = load_json(CONTACTS)['contacts']
    targets = {tuple(r['contact_yx']) for r in contacts if not r['outlet'] and r['marine_water_stage_m'] is None}
    profiles=[]
    for ref in PROFILES:
        state,path=source(ref)
        with np.load(path,allow_pickle=False) as f:
            profiles.append(f['outlet_2'])
    transform_path = root / state['transform']['path']
    checked_sha(transform_path,state['transform']['sha256'])
    transform = NativeTransform.from_json(transform_path)
    return native, targets, profiles, contacts, transform


def run(out):
    native, targets, profiles, contacts, tf = inputs(Path(os.environ['CEAROI_ROOT']))
    y,x=HALO[:2]
    wet=native==3
    fixed=np.zeros_like(wet)
    for a,b,*_ in profiles[0]:
        if y<=a<HALO[2] and x<=b<HALO[3]:fixed[int(a)-y,int(b)-x]=True
    land=~np.isin(native,[0,3])
    sea_components,_=ndimage.label(native==0)
    ocean=sea_components==sea_components[MOUTH[0]-y,MOUTH[1]-x]
    findings={}
    for eight in [False,True]:
        hood=np.ones((3,3)) if eight else ndimage.generate_binary_structure(2,1)
        labels,count=ndimage.label(wet,structure=hood)
        all_targets=Counter(int(labels[i-y,j-x]) for i,j in targets)
        stats=[]
        for label,n in all_targets.items():
            group=labels==label
            rim=ndimage.binary_dilation(group,structure=hood)
            borders=np.argwhere(group) + [y,x]
            stats.append(dict(targets=n,size=int(group.sum()),bbox=[*borders.min(axis=0).tolist(),*borders.max(axis=0).tolist()],edge=bool(any((group[0].any(),group[-1].any(),group[:,0].any(),group[:,-1].any()))),touch_sea=int((rim&ocean).sum()),touch_trunk=int((rim&fixed).sum()),on_trunk=int((group&fixed).sum())))
        findings[str(eight)]=stats
    out.mkdir(parents=True,exist_ok=True)
    (out/'PROBE.json').write_text(json.dumps(findings,indent=1)+'\n',encoding='utf-8')
    chars=np.where(wet,'c',np.where(ocean,'~',np.where(land,'.','?')))
    chars[fixed]='R'
    for a,b in targets:chars[a-y,b-x]='*'
    (out/'MAP.txt').write_text('\n'.join(''.join(row) for row in chars)+'\n',encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);args,_=p.parse_known_args()
    run(args.out)
