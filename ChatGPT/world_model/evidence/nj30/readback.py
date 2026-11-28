"""Independently trace both saved surfaces through each real coast, then remeasure every inland tile."""
import argparse
import os
from pathlib import Path
import traceback
import numpy as np
from world_model.lp_district_window import INPUTS
from world_model.lp_level_plain_bindings import AcceptedPlains
from world_model.lp_terrain_bindings import checked_sha
from world_model.obligations import declared
from world_model.safe_io import load_json
from survey import ROUND, WHOLE, POLICY, save
from verify_tile import check_tile
from world_model.evidence.cj30.route_grade import MarineGrade


def run(out):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',WHOLE,root=root)
    source=root/INPUTS['partition'][0]
    checked_sha(source,INPUTS['partition'][1])
    with np.load(source) as data:
        native=data['cls'],data['lake_id']
    accepted=AcceptedPlains()
    sea=MarineGrade(native,Path(load_json(POLICY)['destination']),root,accepted)
    signed={}
    plan=load_json(ROUND/'survey_r1/out/CONTACTS.json')
    reference={c['id']:c for c in plan['contacts']}
    checks=[]
    for path in sorted(ROUND.glob('carve_r*/out/BATCH.json')):
        batch=load_json(path)
        for key in batch['ready']:
            spec=reference[key]
            record=load_json(path.parent/key/'BUILD.json')
            assert spec['source']==record['source'] and spec['owner_box']==record['owner_box']
            block=record['block']
            if block not in signed:
                bounds=accepted.blocks[tuple(map(int,block.split('/')))]['bbox_yx']
                signed[block]=(*bounds[:2],accepted.window(bounds)[0]['accepted_level_plain'])
            checks.append(dict(tile=key,block=block,run=path.parents[1].name,
                               ocean_grade_min_increment_km=sea.verify(spec),
                               **check_tile(path.parent/key,native,signed)))
    assert checks and len(checks)==len({r['tile'] for r in checks})
    save(out/'VERIFIED.json', dict(tiles=checks,verified=len(checks),corrected_marine_cells=sea.component_cells,
        new_samples=sum(r['new_samples'] for r in checks),area_km2=sum(r['distinct_new_area_km2'] for r in checks)))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,required=True)
    args,_=parser.parse_known_args()
    args.out.mkdir(exist_ok=True,parents=True)
    try:
        run(args.out)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise

