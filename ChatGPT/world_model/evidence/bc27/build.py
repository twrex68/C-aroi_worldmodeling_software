"""Resolve the LP basin place rulings and exercise physical basin corridor requests."""
import argparse
import json
import os
from pathlib import Path
import sys
import traceback

import numpy as np
from world_model.obligations import declared
from world_model.obligations.registry_lib import Registry, parse_place
from world_model.safe_io import file_identity, load_json, resolve_asset

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'mr27'))
from current_inputs import verify_inputs

PLACES = ('P11', 'P9', 'P12')


def lookup(args, data):
    reg = Registry(str(data), str(HERE.parents[1] / 'obligations/REGISTRY.json'))
    found = {}
    for basin in PLACES:
        spec, label = parse_place(reg, basin)
        result = reg.check(spec)
        found[basin] = dict(lookup=label, cells=result['cells'], hits=result['hits'],
                            unlocated=result['untested_ids'], unresolved=result['unresolved_route_corridors'])
        assert 'OBL-R127-1-' + basin in {r['obligation_id'] for r in result['hits']}
    (args.out / 'LOOKUP.json').write_text(json.dumps(found, indent=2)+'\n', encoding='utf-8')


def build(args, data):
    from world_model.district_carver import execute
    from world_model.lp_basin_corridor import CorridorUnavailable, SCHEMA
    lookup_file = HERE / 'lookup_r1/out/LOOKUP.json'
    lookups = load_json(lookup_file)
    results = []
    def read_request(p, label):
        request = args.work / (label+'.json')
        request.write_text(json.dumps(p), encoding='utf-8')
        folder = args.out / label
        state = execute(request, data, folder)
        journal = folder / 'journal/commit-000001.json'
        record = load_json(journal)
        assert state == record['state']
        blob = resolve_asset(journal.parent, record['blob']['path'])
        assert file_identity(blob) == {k:record['blob'][k] for k in ('sha256','bytes')}
        with np.load(blob,allow_pickle=False) as src:
            return state, {k:src[k] for k in src.files}
    for i, basin in enumerate(PLACES):
        matching = [r for r in lookups[basin]['hits'] if r['obligation_id']=='OBL-R127-1-'+basin]
        assert len(matching)==1 and matching[0]['author_verbatim']
        p = dict(schema=SCHEMA, basin=basin, native_bbox=None, receiver_stage_m=35. if basin=='P11' else 0.,
                 grade_m_per_km=.10, side_grade_m_per_km=1.5)
        try:
            state, full = read_request(p, str(i)+'f')
        except CorridorUnavailable as exc:
            results.append(dict(basin=basin, status='HELD_PROTECTED_OR_UNREACHABLE', detail=str(exc),
                                obligation=matching[0]['obligation_id']))
            continue
        box = np.array(state['system_bbox'])
        route, elevations = full['raw_route_yx'], full['route_elevation_m']
        local = tuple((route-box[:2]).T)
        surface, water, dry = (full[key] for key in ('drainage_elevation_m','receiving_water','admissible_plain'))
        np.testing.assert_array_equal(elevations, surface[local], strict=True)
        assert full['source_basin'][local][0] and dry[local][:-1].all() and water[local][-1]
        assert np.all(np.diff(elevations)<0) and elevations[-1]==p['receiver_stage_m']
        assert len(np.unique(route,axis=0))==len(route)
        assert (np.abs(np.diff(route,axis=0)).max(axis=1)==1).all()
        assert (np.isfinite(surface)&water).sum()==1 and not (np.isfinite(surface)&~(water|dry)).any()
        assert np.abs(route[-1]-route[-2]).sum()==1, 'Outlet lacks a shared native cell face'
        mid = route[len(route)//2]
        windows = []
        for radius,label in [(5,'s'),(12,'l')]:
            cut = np.r_[np.maximum(box[:2],mid-radius),np.minimum(box[2:],mid+radius+1)].tolist()
            nested, arrays = read_request(dict(p,native_bbox=cut),str(i)+label)
            assert nested['native_bbox']==cut and nested['source_yx']==state['source_yx'] and nested['shore_yx']==state['shore_yx']
            window = np.s_[cut[0]-box[0]:cut[2]-box[0], cut[1]-box[1]:cut[3]-box[1]]
            for key, value in full.items():
                expected = value[window] if key in ('drainage_elevation_m','receiving_water','source_basin','admissible_plain') else value
                np.testing.assert_array_equal(arrays[key], expected, strict=True)
            windows.append(dict(native_bbox=cut, matching_fields=len(arrays)))
        results.append(dict(basin=basin, status='PASS', obligation=state['source_obligation'],
                            source_yx=state['source_yx'], shore_yx=state['shore_yx'], lake_or_sea_stage_m=p['receiver_stage_m'],
                            source_trial_elevation_m=state['source_stage_m'], route_cells=len(route),
                            length_km=state['length_km'], finite_corridor_cells=state['finite_cells'],
                            eligible_source_cells=state['eligible_source_cells'], total_source_cells=state['source_cells'],
                            windows=windows))
    report = dict(cases=results, lookup_sha256=file_identity(lookup_file)['sha256'],
                  scope='Native physical candidate corridors and dry drainage grades. One wet boundary cell '
                        'per corridor. Interior basin catchments and 50 m detail remain to be constructed.')
    (args.out/'BASINS.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')


def run(args):
    data = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp', [0, 0, 7572, 8192], root=data)
    verify_inputs()
    if args.out.parent.name.startswith('lookup_'):
        lookup(args, data)
    else:
        build(args, data)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('root', 'work', 'out'):
        parser.add_argument('--'+name, type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    args.work.mkdir(parents=True, exist_ok=True)
    try:
        run(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(), encoding='utf-8')
        raise
