"""Independently trace both saved coastal fits to registered sea and verify fixed beds."""
import os
from pathlib import Path
import sys

import numpy as np
import rasterio

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'fo38'))
from verify_o893 import (NATIVE, NO, NativeTransform, District, FRAME, STORE, check_chart,
    declared, dispatch, file_identity, load_json, save, signed_profiles)


def read_one(local, root, plan, tf, profiles, district):
    assert local['registry'] == declared.record()['registry_sha256']
    declared.require_inside('lp',local['native_bounds'],root=root)
    manifest = load_json(STORE/local['release'])
    assert file_identity(STORE/local['receipt']) == manifest['files'][local['receipt']]
    record = load_json(STORE/local['receipt'])
    assert record == {k:v for k,v in local.items() if k not in ('release','prior_trials')}
    assert manifest['summary']['registry'] == local['registry']
    entry = next(item for item in plan['queue'] if item['tile'] == record['source_tile'])
    assert entry['branch'] == local['branch']
    field, proof = zip(*(check_chart(record,paths,manifest,tf,district,profiles,entry)
        for paths in record['files'].values()), strict=True)
    old = field[0][0] != NO
    newer = field[1][0] != NO
    shared = old & newer
    different_support = old ^ newer
    different_stages = shared & (field[0][1] != field[1][1])
    different = different_support | different_stages
    with rasterio.open(STORE/next(iter(record['files'].values()))['terrain']) as source:
        ground,detail = district.window(source.transform,source.shape)
    assert not np.any(different_support & ground & detail)
    compare = record['comparison']
    assert int(different_support.sum()) == compare.get('support_difference',0)
    assert int(different_stages.sum()) == compare.get('common_stage_difference',0)
    varying_detail = int((different_stages & ground & detail).sum())
    assert varying_detail == compare.get('varying_stage_in_registered_detailed_land',0)
    positions = np.argwhere(different)[:64]
    np.testing.assert_array_equal(positions.reshape(-1,2),np.array(compare.get('differing_positions',[]),dtype=int).reshape(-1,2))
    maxima = float(np.max(abs(field[0][0,shared]-field[1][0,shared])))
    assert maxima == record['comparison']['maximum_height_difference_m']
    return dict(status='PASS', branch=record['branch'], registry=record['registry'], release=local['release'],
        both_pitch_m=50., exact_coverage_on_registered_detailed_land=True,
        varying_common_stage_inside_registered_detailed_land=varying_detail,
        varying_support_outside_registered_detailed_land=int(different_support.sum()),
        varying_common_stage_outside_registered_detailed_land=int(different_stages.sum())-varying_detail,
        differing_cell_values=[dict(rc=[int(r),int(c)], both_pairs=[a[:,r,c].tolist() for a in field])
            for r,c in positions], maximum_interfit_bed_difference_m=maxima,
        checks=dict(zip(record['files'],proof,strict=True)))


def main(args):
    root = Path(os.environ['CEAROI_ROOT'])
    candidates = [load_json(path) for path in sorted(HERE.glob('fit_r*/out/BUILT.json'), reverse=True)]
    for candidate in candidates:
        if candidate['status'] == 'PASS':
            declared.require_inside('lp',candidate['native_bounds'],root=root)
    plan = load_json(HERE.parent/'fa33/sites_r2/out/SITES.json')
    tf = NativeTransform.from_json(root/FRAME)
    profiles = signed_profiles()
    with np.load(root/NATIVE) as native:
        district = District(root,tf,native['cls'],native['lake_id'])
    results = [read_one(local,root,plan,tf,profiles,district) for local in candidates if local['status'] == 'PASS']
    assert results
    save(args.out/'VERIFIED.json',dict(status='PASS',results=results))


if __name__ == '__main__':
    dispatch(main)
