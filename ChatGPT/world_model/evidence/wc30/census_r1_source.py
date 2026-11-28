"""Recover the coastal drainage graph, bank datum and existing fine-grid registration."""
import argparse
import json
import os
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.ndimage import distance_transform_edt
from world_model.obligations import declared
from world_model.safe_io import load_json, file_identity

HERE = Path(__file__).resolve().parent
EV = HERE.parent
POLICY = EV / 'rg28/EXTERNAL_RETENTION.json'
REGION = [2300, 7080, 2390, 7155]


def inspect(out):
    declared.require_inside('lp', REGION, root=Path(os.environ['CEAROI_ROOT']))
    store = Path(load_json(POLICY)['destination'])
    release = load_json(store/'releases/24-74-absolute-water-001.json')
    for name, identity in release['files'].items():
        assert file_identity(store/name) == identity
    with np.load(store/'water/24-74/absolute-channel-stations-50m.npz') as data:
        source = data['source_yx']
        receive = data['receiver_yx']
    with np.load(store/'water/24-74/absolute-channel-network.npz') as data:
        node = dict(zip(map(tuple,data['native_yx']),data['water_surface_m']))
        marine = set(map(tuple,data['marine_contacts_yx']))
    delta = receive-source
    direction = Counter(map(tuple,delta.astype(int).tolist()))
    graph = dict(zip(map(tuple,source),map(tuple,receive)))
    def path(p):
        seen = []
        while p in graph:
            assert p not in seen
            seen.append(p)
            p=graph[p]
        return seen+[p]
    main = path((2332,7104))
    labels = Counter(path(p)[-1] for p in graph)
    with np.load(store/'drainage/northeastern-lake/regional-base.npz') as data:
        box = data['native_bbox_yx']
        section = tuple(slice(REGION[i]-box[i],REGION[i+2]-box[i]) for i in (0,1))
        ground = data['regional_ground_m'][section]
    nearest = distance_transform_edt(~np.isfinite(ground),return_distances=False,return_indices=True)
    def record(p):
        i,j=np.array(p)-REGION[:2]
        near=tuple(nearest[:,i,j])
        return dict(yx=list(map(int,p)),stage_m=float(node.get(p,0.)),nearest_ground_m=float(ground[near]),ground_yx=(np.array(near)+REGION[:2]).tolist())
    doc=dict(source_box=[*source.min(axis=0).tolist(),*(source.max(axis=0)+1).tolist()],
             directions={str(k):v for k,v in direction.items()},receiving_components={str(k):v for k,v in labels.items()},
             marine_receivers=sum(p in marine for p in labels),main=[record(p) for p in main],
             present_bank=load_json(store/'releases/24-74-inland-bank-001.json')['summary'])
    (out/'GEOGRAPHY.json').write_text(json.dumps(doc,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True)
    a,_=p.parse_known_args()
    a.out.mkdir(parents=True,exist_ok=True)
    inspect(a.out)
