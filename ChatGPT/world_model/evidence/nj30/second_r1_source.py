"""Independently verify fine surfaces in bounded workers sharing one parent ocean census."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import os
from pathlib import Path
import traceback
import numpy as np
from world_model.lp_district_window import INPUTS
from world_model.lp_level_plain_bindings import AcceptedPlains
from world_model.lp_terrain_bindings import checked_sha
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity
from world_model.evidence.cj30.route_grade import MarineGrade
from survey import ROUND, WHOLE, POLICY, save
from verify_tile import check_tile


def natives():
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',WHOLE,root=data)
    path=data/INPUTS['partition'][0]
    checked_sha(path,INPUTS['partition'][1])
    with np.load(path) as z:
        return z['cls'],z['lake_id']


def initialize():
    global NATIVE,ACCEPTED,MASKS
    NATIVE=natives()
    ACCEPTED=AcceptedPlains()
    MASKS={}


def verify(task):
    src,path,minimum=task
    original=src['source']
    block=original['block']
    key=src['id']
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',src['owner_box'],root=data)
    record=load_json(path/'BUILD.json')
    assert original==record['source'] and src['owner_box']==record['owner_box']
    if block not in MASKS:
        box=ACCEPTED.blocks[tuple(map(int,block.split('/')))]['bbox_yx']
        MASKS[block]=(*box[:2],ACCEPTED.window(box)[0]['accepted_level_plain'])
    return dict(tile=key,block=block,run=path.parents[1].name,ocean_grade_min_increment_km=minimum,
                **check_tile(path,NATIVE,MASKS))


def main(out):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',WHOLE,root=data)
    plan={c['id']:c for c in load_json(ROUND/'survey_r1/out/CONTACTS.json')['contacts']}
    ocean=MarineGrade(natives(),Path(load_json(POLICY)['destination']),data,AcceptedPlains())
    tasks=[]
    for path in sorted(ROUND.glob('carve_r*/out/BATCH.json')):
        for key in load_json(path)['ready']:
            tasks.append((plan[key],path.parent/key,ocean.verify(plan[key])))
    marine_count=ocean.component_cells
    del ocean
    assert len(tasks)==len(plan)
    parts=('first','second','third')
    part=out.parent.name.split('_')[0]
    if part in parts:
        # Each batch retains its own geographic and drainage readback so a retry
        # does not repeat the other parcels. Two workers fit the shared memory ceiling.
        group=tasks[parts.index(part)::len(parts)]
        with ProcessPoolExecutor(max_workers=2,initializer=initialize) as pool:
            rows=list(pool.map(verify,group,chunksize=2))
        save(out/'PART.json',dict(tiles=rows,corrected_marine_cells=marine_count))
        return
    rows=[]
    for part in parts:
        packet=load_json(sorted(ROUND.glob(part+'_r*/out/PART.json'))[-1])
        assert packet['corrected_marine_cells']==marine_count
        rows.extend(packet['tiles'])
    for row in rows:
        path=ROUND/row['run']/'out'/row['tile']
        assert file_identity(path/'BUILD.json')==row['build']
        assert file_identity(path/'INLAND.npz')==row['packet']
    assert len(rows)==len(set(r['tile'] for r in rows))==len(plan)
    save(out/'VERIFIED.json',dict(tiles=rows,verified=len(rows),corrected_marine_cells=marine_count,
        new_samples=sum(r['new_samples'] for r in rows),area_km2=sum(r['distinct_new_area_km2'] for r in rows)))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,required=True)
    args,_=parser.parse_known_args()
    args.out.mkdir(exist_ok=True,parents=True)
    try:
        main(args.out)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise

