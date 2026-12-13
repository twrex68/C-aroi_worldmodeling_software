"""Compare the named bounded adapter with the historical direct construction."""
import argparse
from pathlib import Path
from unittest.mock import patch

import numpy as np
import l3_plains_stage_v154 as producer
from world_model.district_carver import network_entry
from world_model.evidence.jn21 import candidate as historical
from world_model.evidence.t001a04.replay import compare_bits
from world_model.harness.native_release import active_input
from world_model.harness.replay_release import digest, read, require
from world_model.manufactured_join import FORM, inputs
from world_model.obligations import declared
from world_model.safe_io import write_new_json


def compare(root, out):
    declared.require_inside('lp', [4085, 3757, 4095, 3765], root=root)
    record, control, receipt = active_input(root,out)
    evidence = root/'ChatGPT/world_model/evidence'
    pinned = read(evidence/'jn21/PREFLIGHT.json')['pinned']
    def checked(relative):
        path = evidence/relative
        require(digest(path) == pinned[path.relative_to(root).as_posix()], 'Changed frozen input: '+relative)
        return path

    manifest = read(checked('pr21/baseline_r1/out/FIXTURES.json'))
    case, = [row for row in manifest['cases'] if row['name'] == 'east_small']
    source = historical.pack(checked('pr21/baseline_r1/out/'+case['input']))
    require(all(historical.array_sha(source[k]) == v for k,v in case['arrays_sha256'].items()),
            'Frozen fixture array changed')
    geometry = {k: source[k] for k in ('gyy', 'gxy', 'gyx', 'gxx', 'area_km2')}
    base, fixed, parent, ports = (source[k] for k in ('base','context','parent','ports'))
    authored = np.zeros_like(fixed)
    cfg = inputs(root)['plain']
    opts = manifest['constructor_options']
    require(opts == historical.options_for(cfg), 'Frozen constructor options changed')
    direct, stages, report, graft = historical.run_plain(
        parent, base, authored, fixed, ports, geometry, source['noise'], source['distance_m'],
        opts, crop_reference=source['raw_reference'])
    y0, y1, x0, x1 = case['bounds']
    full = manifest['full_plain_frame']
    frame = dict(full, H=y1-y0, W=x1-x0, lat_n=full['lat_n']-y0*full['dlat_deg'],
                 lon_w=full['lon_w']+x0*full['dlon_deg'])
    observed = {}
    # The historical fixture slices the larger panel's noise, metric and taper.
    # Supply the same frozen arrays at the wrapper's input-preparation boundary.
    # Only the evidence worker installs the archived crop forest on either call.
    with historical.route_graft(None, None, observed, source['raw_reference']), \
         patch.object(producer, 'district_metric_noise', return_value=(source['noise'],manifest['noise_geometry'])), \
         patch.object(producer, 'district_control_distance', return_value=source['distance_m']), \
         patch.object(producer, 'district_latlon_geometry', return_value=(None,geometry)):
        height, saved, generation = network_entry('network_first_native')(
            base, authored, fixed, ports, opts['targets'], enabled=True, metric_frame=frame,
            seed=cfg['seed'], taper_m=opts['taper_m'], pit_repair_parent_m=parent,
            construction=dict(form=FORM, raise_relief_factor=2., max_lower_m=opts['max_lower_m']))
    for name, actual, wanted in [('PLAIN',height,direct), ('lower_m',saved['lower_m'],stages['lower_m']),
                                 ('upper_m',saved['upper_m'],stages['upper_m'])]:
        np.save(out/(name+'.npy'), actual, allow_pickle=False)
        np.save(out/('direct_'+name+'.npy'), wanted, allow_pickle=False)
        compare_bits(name, actual, wanted)
    require(graft['bounded_forest'] == observed['bounded_forest'] and generation['constructor'] == report,
            'Crop treatment or constructor report differs')
    write_new_json(out/'RESULT.json', dict(case=case['name'], method=generation['method'],
        replay_input=receipt, worker_release=record['release'], forest=observed['bounded_forest'],
        constructor=report, archived_placement=control['historical']['archived_front']))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for key in ('root','work','out'):
        parser.add_argument('--'+key, required=True, type=Path)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=False)
    try:
        compare(args.root, args.out)
    except Exception:
        import traceback
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(), encoding='utf8')
        raise
