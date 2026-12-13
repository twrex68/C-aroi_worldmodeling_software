"""Locate independently owned land behind installed north- and south-facing 50 m coasts."""
import argparse
from collections import Counter
import json
import math
import os
from pathlib import Path

import numpy as np
from scipy import ndimage
from cearoi_native_geom_v1 import NativeTransform
from world_model import lp_mega_rivers
from world_model.lp_district_window import INPUTS
from world_model.lp_level_plain_bindings import AcceptedPlains
from world_model.lp_river_meanders import TRANSFORM, TRANSFORM_SHA
from world_model.lp_terrain_bindings import checked_sha
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

ROUND = Path(__file__).resolve().parent
EV = ROUND.parent
WHOLE = [0, 0, 7572, 8192]
POLICY = EV / 'rg28/EXTERNAL_RETENTION.json'


def save(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n', encoding='utf-8')


def survey(out):
    root = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp', WHOLE, root=root)
    store = Path(load_json(POLICY)['destination'])
    source_plan = load_json(EV / 'dl29/census_r1/out/TILES.json')
    candidates = {row['id']: row for row in source_plan['tiles'] if row['shore'] in ('N','S')}
    part = root / INPUTS['partition'][0]
    checked_sha(part, INPUTS['partition'][1])
    checked_sha(root / TRANSFORM, TRANSFORM_SHA)
    tr = NativeTransform.from_json(root / TRANSFORM)
    with np.load(part) as f:
        cls, lake = f['cls'], f['lake_id']
    previous = load_json(EV / 'co28/plan_r1/out/TILES.json')
    boxes = [r['box'] for r in previous['existing']] + [r['native_bbox'] for r in previous['tiles']]
    boxes += [load_json(EV / 'ba28/plan_r2/out/FRAME.json')['box'], [2348, 7123, 2358, 7132]]
    boxes += [r['native_bbox'] for r in load_json(EV / 'fb28/export_r1/out/PUBLISHED.json')['spatial_units']]
    boxes.append([0, 0, source_plan['northern_reservation_native_row'], WHOLE[3]])
    sources = {}
    for path in sorted((store / 'releases').glob('*.json')):
        if not path.name.startswith(('coastal-plain-frontage-', 'coastal-catchments-', 'inland-plain-42-19-')):
            continue
        release = load_json(path)
        cat = release['summary']['catalog']
        assert file_identity(store / cat) == release['files'][cat]
        for row in load_json(store / cat):
            boxes.append(row['native_bbox'])
            if row['tile'] in candidates:
                sources[row['tile']] = dict(row, release=path.name, release_identity=file_identity(path),
                                            packet_identity=release['files'][row['receiver_and_restart']])
    assert set(sources) == set(candidates) and len(candidates) == 503
    west = load_json(EV/'cj30/survey_r2/out/CONTACTS.json')
    boxes += [c['owner_box'] for c in west['contacts']]
    boxes += [[2331,7103,2368,7131], load_json(EV/'ud30/census_r1/out/CONTROL.json')['native_bbox']]
    occupied = np.zeros(cls.shape, bool)
    for a,b,c,d in boxes:
        occupied[a:c,b:d] = True
    signed = AcceptedPlains()
    with np.load(EV/'fc29/cargo_r1/out/cells.npz') as f:
        cy,cx = f['checked_native_yx'].T
        occupied[cy,cx] = True
    groups = {}
    proposals = []
    stopped = Counter()
    graphpath = EV.parents[2] / lp_mega_rivers.REFERENCE['path']
    checked_sha(graphpath, lp_mega_rivers.REFERENCE['sha256'])
    graph = load_json(graphpath)
    far = 32
    for key, s in candidates.items():
        old = sources[key]
        block = old['block']
        a,b,c,d = old['native_bbox']
        if block not in groups:
            data = signed.blocks[tuple(map(int, block.split('/')))]
            top,left,bottom,right = data['bbox_yx']
            eligible = signed.window([top,left,bottom,right])[0]['accepted_level_plain']
            assert eligible.shape == (bottom-top,right-left)
            assert np.all(cls[top:bottom,left:right][eligible] == 12)
            assert np.all(lake[top:bottom,left:right][eligible] == 0)
            ext = [max(0,top-far),max(0,left-far),min(WHOLE[2],bottom+far),min(WHOLE[3],right+far)]
            y,x,y1,x1 = ext
            marine_faces = (cls[y:y1,x:x1] == 0) & (lake[y:y1,x:x1] == 0)
            lat = tr.latlon((top+bottom)*.5,(left+right)*.5)[0]
            dy,dx = tr.step_km(float(lat))
            distance = ndimage.distance_transform_edt(~marine_faces, sampling=(dy,dx))
            guides = lp_mega_rivers.window(graph,ext)[0]['mega_river_guide'] != 0
            blocked = ndimage.binary_dilation(guides,structure=np.ones((3,3),bool))
            occupied[y:y1,x:x1] |= blocked
            groups[block] = (top,left,bottom,eligible,distance,y,x)
        top,left,bottom,eligible,distance,y,x = groups[block]
        step = 1 if old['shore'] == 'N' else -1
        first = c if step > 0 else a - 1
        width = 0
        reason = 'reached eight-row coastal grade window'
        for row in range(first,first+8*step,step):
            if not top<=row<bottom or not eligible[row-top,b-left:d-left].all():
                reason = 'signed foot stops'
                break
            if occupied[row,b:d].any():
                reason = 'another construction or protected feature owns cells'
                break
            if (distance[row-y,b-x:d-x] < distance[row-step-y,b-x:d-x]-1e-9).any():
                reason = 'grade turns to another shore'
                break
            width += 1
        if width*s['subdivision_yx'][0] < 90:
            stopped[reason] += 1
            continue
        box = [c,b,c+width,d] if step > 0 else [a-width,b,a,d]
        occupied[box[0]:box[2],b:d] = True
        proposals.append(dict(id=key, status='READY', stopping=reason, source=old, source_spec=s,
            owner_box=box, inland_native_rows=width, new_samples=width*s['subdivision_yx'][0]*s['shape'][1]))
    proposals.sort(key=lambda row:(row['source']['block'],row['id']))
    save(out/'CONTACTS.json',dict(candidates=len(candidates), admitted=len(proposals), excluded=stopped,
         blocks=len({p['source']['block'] for p in proposals}), old_rectangles=len(boxes),
         new_samples=sum(p['new_samples'] for p in proposals), contacts=proposals,
         signed_partition=INPUTS['partition'][1], active_registry=declared.record()['registry_sha256']))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,required=True)
    args,_=parser.parse_known_args()
    args.out.mkdir(exist_ok=True, parents=True)
    try:
        survey(args.out)
    except Exception:
        import traceback
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise

