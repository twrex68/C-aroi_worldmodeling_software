"""Stream full approved 50 m inland wet-bed sections and stage grids to the D-117 store."""
import argparse
import json
import math
import os
from pathlib import Path
import tempfile
import time
import traceback

import numpy as np

from world_model.district_carver import execute
from world_model.lp_north_waterway import lake_approach, load_north, north_sections
from world_model.lp_production_store import publish
from world_model.lp_waterway import SCHEMA, MAX_ROWS, SPACING_M, build_sections, load_course, sectional_clearance
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json


HERE = Path(__file__).resolve().parent
MODEL = HERE.parents[1]
POLICY = HERE.parent/'rg28/EXTERNAL_RETENTION.json'
CHUNK = 2048


def save(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False)+'\n', encoding='utf-8')


def publish_files(batch, sources, summary, policy, work):
    files = {name: (path, file_identity(path)) for name, path in sources.items()}
    root = Path(policy['destination'])
    for retry in range(60):
        try:
            outcome = publish(root, batch, files, summary, policy, work)
        except OSError as exc:
            if getattr(exc, 'winerror', None) not in (32, 33) or retry == 59:
                raise
            time.sleep(.2)
        else:
            return {k:outcome[k] for k in ('manifest', 'sha256', 'verified_files')}


def section_release(course, label, course_names, generate, args, policy):
    count = math.ceil(course.chainage_m[-1]/SPACING_M)+1
    outputs = []
    for start in range(0, count, CHUNK):
        stop = min(start+CHUNK, count)
        parts = [generate(course, lo, min(lo+MAX_ROWS, stop)) for lo in range(start, stop, MAX_ROWS)]
        fields = {k: (parts[0][k] if k == 'offset_m' else np.concatenate([p[k] for p in parts], axis=0))
                  for k in parts[0]}
        for p in parts[1:]:
            assert np.array_equal(parts[0]['offset_m'], p['offset_m'])
        del parts
        check = sectional_clearance(fields, course.cargo, course.width_floor_m)
        assert check['sectional_pass'] and check['folded_cargo_corridor_quads'] == 0
        base = f'{start:05d}-{stop:05d}'
        with tempfile.TemporaryDirectory(dir=args.work) as tmp:
            folder = Path(tmp)
            tile = folder/'water.npz'
            np.savez_compressed(tile, **fields)
            prefix = f'water/inland/{label}/'
            sources = {prefix+base+'.npz': tile}
            if not start:
                names = ('lp_waterway.py', 'lp_north_waterway.py', 'lp_north_confluence.py', 'lp_named_lake_controls.py',
                         'lp_channel_spine.py', 'lp_terrain_bindings.py', 'registration.py', 'cell_area.py')
                meta = dict(schema='lp-inland-strip-v1', reach=course_names, stations=count,
                    columns=len(fields['offset_m']), spacing_m=SPACING_M, length_m=course.chainage_m[-1],
                    origin='Sample centres on the registered LP native grid; y row, x column. Each wet sample owns a bed and water stage in metres relative to planet mean sea level.',
                    affine_native_centers_to_lonlat=list(course.affine), planet_radius_m=course.radius_m,
                    spherical_stationing='Great-circle along and across. Chainage capped exactly at terminal station.',
                    source_inputs=course.sources, control_code={n:file_identity(MODEL/n)['sha256'] for n in names},
                    operator='build_sections' if label=='south' else 'north_sections',
                    share_rules='Signed lake bed and stage own lake contacts. Northern branches use one geographic surface at junctions and shores.',
                    named_lake_id='0 none, 1 Wuran, 2 Osul, 3 Carrand, 4 Saral; consult numeric code map',
                    cargo=course.cargo, chunk_stations=CHUNK, build_subspan=MAX_ROWS,
                    station_interval='Half-open [start,stop). Adjacent chunks own disjoint rows.')
                from world_model.lp_named_lake_controls import LAKE_IDS
                meta['named_lake_id'] = LAKE_IDS
                doc = folder/'metadata.json'
                save(doc, meta)
                sources[f'restart/inland/{label}/grid.json'] = doc
            summary = dict(kind='curvilinear_wet_bed_and_water_stage', reach=label, stations=[start,stop],
                station_count=stop-start, columns=len(fields['offset_m']), wet_samples=int(fields['wet'].sum()),
                datum='planet_mean_sea_level', spacing_m=50)
            outs = publish_files(f'inland-water-{label}-{start:05d}', sources, summary, policy, args.work)
            outputs.append(dict(**summary, **outs))
    return outputs


def turn_release(data, args, policy):
    sources = {}
    state_by_node = []
    with tempfile.TemporaryDirectory(dir=args.work) as tmp:
        folder = Path(tmp)
        for i in range(5):
            request = folder/f'{i}.json'
            save(request, {'schema':SCHEMA, 'waterway':'northern_turn', 'node':i, 'half_span_m':500})
            state = execute(request, data, folder/f't{i}')
            journal = folder/f't{i}'/'journal'
            doc = load_json(journal/'commit-000001.json')
            blob = journal/doc['blob']['path']
            assert file_identity(blob)['sha256'] == doc['blob']['sha256'] and state == doc['state']
            sources[f'water/inland/turns/{i}.npz'] = blob
            metadata = folder/f'meta{i}.json'
            save(metadata, state)
            sources[f'restart/inland/turns/{i}.json'] = metadata
            state_by_node.append(dict(name=state['node'], native_yx=state['node_yx'], stage_m=state['level_m']))
        sources['drainage/inland/carrand-native-transit.json'] = HERE.parent/'nf27/interior_r1/out/CARRAND.json'
        return publish_files('inland-water-turns', sources, dict(grid_m=50, nodes=state_by_node, local_half_span_m=500,
            across_carrand='Signed native lake route; 50 m inundated lake interior remains unbuilt.'), policy, args.work)


def run(args):
    data = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp', [0,0,7572,8192], root=data)
    policy = load_json(POLICY)
    assert policy['destination'] == r'F:\LP-terrain' and policy['cap_bytes'] == 10**12
    mode = args.work.parent.name.split('_')[0]
    args.work.mkdir(parents=True, exist_ok=True)
    out = []
    if mode == 'south':
        out += section_release(load_course(data), 'south', ['saral','carrand'], build_sections, args, policy)
    elif mode == 'north':
        for i, course in enumerate(load_north(data)):
            out += section_release(course, f'north{i}', course.name, north_sections, args, policy)
            if course.name[0] in course.lakes:
                shore = lake_approach(course)
                out += section_release(shore, f'shore{i}', shore.name, north_sections, args, policy)
        out.append(turn_release(data, args, policy))
    else:
        raise ValueError('Unknown water dispatch group '+mode)
    save(args.out/'PUBLISHED.json', dict(status='PASS', mode=mode, chunks=out))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for option in ('root','work','out'):
        parser.add_argument('--'+option, type=Path, required=True)
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    try:
        run(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
