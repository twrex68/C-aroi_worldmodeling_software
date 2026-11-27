"""Build native northern channel controls from the approved bed family and D-109 stages."""
import argparse
from collections import defaultdict
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

import numpy as np

from world_model.lp_channel_spine import fit_reach
from world_model.obligations import declared

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'xp27'))
from current_inputs import BOX, verify_inputs
from navigation import Sources, read_north


def build(out):
    data = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp', BOX, root=data)
    verify_inputs()
    src = Sources(data)
    def control(path, digest):
        return src.document(dict(path='ChatGPT/world_model/' + path, sha256=digest))
    fit = control('evidence/hv27/grades_r1/out/GRADES.json',
                  'ea539fea2f56ed549ed1543d167e3d2d89151a26fdf53a44d2baa927489094f0')
    basins = control('profiles/carrand_intermediate_basins_approval_v1.json',
                     fit['inputs']['carrand_intermediate_basins_approval_v1.json'])
    stages = control('profiles/lp_d109_water_and_high_plains_v1.json', fit['profile_sha256'])
    signed = src.document(stages['approved_relative_beds'])
    reaches, wet, depth, origin, _ = read_north(src)
    pools = [(r['guide_start_km'], r['guide_end_km']) for r in basins['proposal']
             if r['proposed_character'] == 'lake basin']
    fits = {r['upstream']: r for r in fit['reaches']}
    locations = {}
    for lake in signed['accepted_lakes']:
        geometry = src.document(lake['control'])
        with src.archive(lake['payload']) as bed:
            native_origin = geometry['origin_native_yx']
            points = (bed['cell_y'].astype('int64') + native_origin[0]) * max(BOX) + bed['cell_x'] + native_origin[1]
            locations[lake['lake']] = np.sort(points)
    fields = defaultdict(list)
    metadata = []
    for i, reach in enumerate(reaches):
        start, end = reach['source'], reach['destination']
        course = np.array(reach['course_native_yx'], dtype=int)
        coord = tuple((course - origin).T)
        assert wet[coord].all()
        s = np.array(reach['chainage_km'])
        row = fits[start]
        assert row['downstream'] == end
        lake_spans = pools if start == 'carrand' else []
        surface, bed = fit_reach(s, lake_spans, row['possible_stage_start_m'],
                                 row['possible_stage_end_m'], depth[coord])
        if start in stages['lakes']:
            assert surface[0] == stages['lakes'][start]['design_surface_m']
        # The named lake rasters own their entire footprint, including any guide overlap.
        key = course[:, 0].astype('int64') * max(BOX) + course[:, 1]
        lake_owned = np.logical_or.reduce([np.isin(key, keys) for keys in locations.values()])
        pool_id = np.zeros(len(s), dtype='int8')
        for j, (left, right) in enumerate(lake_spans, 1):
            pool_id[(s >= left) & (s <= right)] = j
        for name, array in dict(native_yx=course, chainage_km=s, stage_m=surface, bed_m=bed,
                                lake_owned=lake_owned, pool_id=pool_id,
                                reach_id=np.full(len(s), i, dtype='int8')).items():
            fields[name].append(array)
        metadata.append(dict(id=i, source=start, destination=end, stations=len(s),
                             inland=end != 'falls_head', length_km=float(s[-1])))
    arrays = {key: np.concatenate(values) for key, values in fields.items()}
    pts, index, reverse = np.unique(arrays['native_yx'], axis=0, return_index=True, return_inverse=True)
    ok = ~(arrays['lake_owned'] | ~np.isfinite(arrays['bed_m']))
    shared = []
    for cell in np.flatnonzero(np.bincount(reverse) > 1):
        ix = np.flatnonzero(reverse == cell)
        stage_range = float(np.ptp(arrays['stage_m'][ix]))
        shared.append(dict(native_yx=pts[cell].tolist(), occurrences=len(ix), stage_range_m=stage_range))
        if stage_range > 1e-8:
            ok[ix] = False
    keep = index[ok[index]]
    arrays.update(control_native_yx=arrays['native_yx'][keep], control_stage_m=arrays['stage_m'][keep],
                  control_bed_m=arrays['bed_m'][keep])
    out.mkdir(parents=True, exist_ok=True)
    asset = out / 'NORTHERN_SPINE.npz'
    np.savez_compressed(asset, **arrays)
    result = dict(reaches=metadata, stations=len(ok), accepted_native_controls=len(keep),
                  named_lake_owned_stations=int(arrays['lake_owned'].sum()),
                  unsupported_bed_stations=int(np.count_nonzero(~np.isfinite(arrays['bed_m']))),
                  shared_points=shared, source_hashes=src.hashes, payload_sha256=sha256(asset.read_bytes()).hexdigest(),
                  fit='Provisional confluence stages from the minimum-maximum-grade fit. The falls-head branch ends upstream of the sea falls. Only the unique control arrays may be applied to channel terrain.')
    (out / 'NORTHERN_SPINE.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n', encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    args, _ = parser.parse_known_args()
    build(args.out)
