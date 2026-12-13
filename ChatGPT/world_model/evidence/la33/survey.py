"""Trace available D-115 plain interiors inland from actual receiving terrain."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import traceback

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

from world_model import lp_mega_rivers
from world_model.evidence.cj30.route_grade import MarineGrade
from world_model.evidence.ro28.region import sphere, km
from world_model.lp_district_window import INPUTS
from world_model.lp_level_plain_bindings import AcceptedPlains
from world_model.lp_terrain_bindings import checked_sha
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE = Path(__file__).resolve().parent
EV = HERE.parent
WHOLE = [0, 0, 7572, 8192]
POLICY = EV / 'rg28/EXTERNAL_RETENTION.json'


def write(path, doc):
    path.write_text(json.dumps(doc, indent=2, allow_nan=False) + '\n', encoding='utf-8')


def geography_inputs(data,store,*,west,legacy_east_separate=False):
    declared.require_inside('lp', WHOLE, root=data)
    part = data / INPUTS['partition'][0]
    checked_sha(part, INPUTS['partition'][1])
    with np.load(part) as source:
        cls, lake = source['cls'], source['lake_id']
    accepted = AcceptedPlains()
    grade = MarineGrade((cls, lake), store, data, accepted)
    tr = grade.transform
    source_plan='cj30/survey_r2/out/CONTACTS.json' if west else 'nj30/survey_r1/out/CONTACTS.json'
    fronts=load_json(EV/source_plan)['contacts']
    selected_prefix='coastal-plain-inland-west-' if west else 'coastal-plain-inland-ns-'
    old_plan = load_json(EV/'co28/plan_r1/out/TILES.json')
    boxes = [r['box'] for r in old_plan['existing']]
    if not legacy_east_separate:
        boxes.extend(r['native_bbox'] for r in old_plan['tiles'])
    boxes.extend([load_json(EV/'ba28/plan_r2/out/FRAME.json')['box'], [2331,7103,2368,7131],
                  [2348,7123,2358,7132], load_json(EV/'ud30/outercensus_r1/out/GEOGRAPHY.json')['native_bbox']])
    boxes.extend(r['native_bbox'] for r in load_json(EV/'fb28/export_r1/out/PUBLISHED.json')['spatial_units'])
    boxes.append([0,0,load_json(EV/'dl29/census_r1/out/TILES.json')['northern_reservation_native_row'],WHOLE[3]])
    sources = {}
    for path in sorted((store/'releases').glob('*.json')):
        if not path.name.startswith(('coastal-plain-frontage-','coastal-plain-inland-','coastal-catchments-','inland-plain-42-19-')):
            continue
        release = load_json(path)
        cat = release['summary']['catalog']
        assert file_identity(store/cat) == release['files'][cat]
        for unit in load_json(store/cat):
            boxes.append(unit['native_bbox'])
            if path.name.startswith(selected_prefix):
                source = unit['source_tile']
                assert source not in sources
                sources[source] = dict(unit, manifest=path.name, manifest_sha=file_identity(path)['sha256'],
                                       restart_sha=release['files'][unit['receiver_and_restart']]['sha256'])
    assert len(sources) == len(fronts)
    occupied = np.zeros(cls.shape, bool)
    for a,b,c,d in boxes:
        occupied[a:c,b:d] = True
    with np.load(EV/'fc29/cargo_r1/out/cells.npz') as packet:
        sy,sx = packet['checked_native_yx'].T
        occupied[sy,sx] = True
    # Named endorheic and redirected source catchments have separate outlet controls.
    registry = load_json(EV.parent/'obligations/REGISTRY.json')['obligations']
    def leaves(loc):
        if loc and loc['type'] == 'any_of':
            for child in loc['locators']:
                yield from leaves(child)
        elif loc:
            yield loc
    label_sets = {}
    for row in registry:
        if row['status'] != 'CURRENT' or not row['obligation_id'].startswith(('OBL-R127-1-P','OBL-R127-1-L','OBL-R128-1-L')):
            continue
        for loc in leaves(row.get('locator')):
            if loc.get('type') == 'npz_label':
                key = loc['path'], loc['key']
                label_sets.setdefault(key,set()).update(loc['values'])
            elif loc.get('type') == 'bbox':
                a,b,c,d = map(int,loc['yxyx'])
                occupied[a:c,b:d] = True
    for (path,key),values in label_sets.items():
        with np.load(data/path) as fields:
            labels=fields[key]
            assert labels.shape == occupied.shape
            occupied |= np.isin(labels, sorted(values))
    graphfile = EV.parents[2] / lp_mega_rivers.REFERENCE['path']
    checked_sha(graphfile, lp_mega_rivers.REFERENCE['sha256'])
    graph = load_json(graphfile)
    # Actual native dry/marine interfaces, measured on the Cëaroi sphere.
    face_points=[]
    for sy,sx in ((0,1),(0,-1),(1,0),(-1,0)):
        yy,xx=np.where(grade.ocean[1:-1,1:-1] & (cls[1+sy:cls.shape[0]-1+sy,1+sx:cls.shape[1]-1+sx] >= 4))
        face_points.append(np.column_stack([yy+1+sy*.5,xx+1+sx*.5]))
    allfaces=np.concatenate(face_points)
    tree = cKDTree(sphere(tr,*allfaces.T))
    return cls,lake,grade,tr,accepted,fronts,sources,occupied,graph,allfaces,tree


def main(out):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp', WHOLE, root=data)
    store=Path(load_json(POLICY)['destination'])
    cls,lake,grade,tr,accepted,fronts,sources,occupied,graph,allfaces,tree=geography_inputs(data,store,west=True)
    contacts=[]
    skipped=Counter()
    for block in sorted({r['source']['block'] for r in fronts}):
        info=accepted.blocks[tuple(map(int,block.split('/')))]
        top,left,bottom,right=info['bbox_yx']
        eligible=accepted.window([top,left,bottom,right])[0]['accepted_level_plain']
        ext=[max(0,top-2),max(0,left-2),min(WHOLE[2],bottom+2),min(WHOLE[3],right+2)]
        y,x,ye,xe=ext
        guide=lp_mega_rivers.window(graph,ext)[0]['mega_river_guide'] != 0
        occupied[y:ye,x:xe] |= ndimage.binary_dilation(guide,structure=np.ones((3,3),bool))
        yy,xx=np.mgrid[y:ye,x:xe]
        dist=km(tree.query(sphere(tr,yy,xx))[0])
        for front in (r for r in fronts if r['source']['block']==block):
            source=sources[front['id']]
            a,b,c,d=source['native_bbox']
            assert [a,b,c,d] == front['owner_box']
            sx=front['source_spec']['subdivision_yx'][1]
            end=d
            stop='signed plain edge'
            for col in range(d,right):
                sel=np.s_[a-top:c-top,col-left]
                if not eligible[sel].all():
                    break
                if occupied[a:c,col].any():
                    stop='protected feature or existing terrain'
                    break
                # Check flanking with half a native row of interpolation support.
                if np.any(np.diff(dist[a-y-1:c-y+1,col-x-1:col-x+1],axis=1)<-1.e-9):
                    stop='rising terrain points to a different coast'
                    break
                end=col+1
            if (end-d)*sx < 93:
                skipped[stop] += 1
                continue
            box=[a,d,c,end]
            assert np.all(cls[a:c,d:end]==12) and np.all(lake[a:c,d:end]==0)
            occupied[a:c,d:end]=True
            support=np.round(dist[a-y-1:c-y+1,d-x-1:end-x+1],9)
            contacts.append(dict(id=front['id'], block=block, source=source, coast=front['source'], owner=box,
                                 sub=front['source_spec']['subdivision_yx'], coast_km=support.tolist(), stopping=stop))
    contacts.sort(key=lambda row:(row['block'],row['id']))
    out.mkdir(exist_ok=True,parents=True)
    write(out/'CONTACTS.json',dict(registry=declared.record()['registry_sha256'], connected_native_marine_cells=grade.component_cells,
          coastline_faces=len(allfaces), first_stage_sources=len(fronts), exclusions=skipped, contacts=contacts,
          new_native_cells=sum((c-a)*(d-b) for a,b,c,d in (r['owner'] for r in contacts))))
    assert contacts


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True)
    args,_=p.parse_known_args()
    args.out.mkdir(exist_ok=True,parents=True)
    try:
        main(args.out)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
