"""Build the signed C fixture with v154 and the original two-component journal."""
import argparse
from pathlib import Path
from shutil import copyfile
import traceback
from unittest.mock import patch
from zipfile import ZipFile

import numpy as np
import l3_plains_stage_v154 as producer
from world_model.district_carver import network_entry
from world_model.evidence.jn21 import candidate as journal
from world_model.evidence.t001a04.replay import WestChart, compare_bits
from world_model.frozen_replay import dispatch_with_inputs
from world_model.harness import dispatch_release as scope
from world_model.harness.replay_release import digest, read, require
from world_model.manufactured_join import FORM, FRONT, PLAIN, inputs
from world_model.safe_io import write_new_json


class SavedFront(Exception):
    """Deliberate interruption immediately after the front commit."""


def run(root, work, out):
    size, control, receipt = scope.active_input(root, work, out)
    case = receipt['case']
    evidence = root/'ChatGPT/world_model/evidence'
    prior = read(evidence/'jn21/PREFLIGHT.json')
    def frozen(rel):
        path = evidence/rel
        require(digest(path) == prior['pinned'][path.relative_to(root).as_posix()], 'Changed input: '+rel)
        return path

    manifest = read(frozen('pr21/baseline_r1/out/FIXTURES.json'))
    crop, = [c for c in manifest['cases'] if c['name'] == case]
    src = journal.pack(frozen('pr21/baseline_r1/out/'+crop['input']))
    y0, y1, x0, x1 = crop['bounds']
    require(crop['bounds'] == control['registration']['plain_local_bounds'], 'Changed crop bounds')
    cfg = inputs(root)['plain']
    opts = manifest['constructor_options']
    require(opts == journal.options_for(cfg), 'Changed constructor options')
    full = manifest['full_plain_frame']
    frame = dict(full, H=y1-y0, W=x1-x0, lat_n=full['lat_n']-y0*full['dlat_deg'],
                 lon_w=full['lon_w']+x0*full['dlon_deg'])
    geo = {key:src[key] for key in ('gyy','gxy','gyx','gxx','area_km2')}
    front = np.load(frozen('ja21/candidate_r1/out/FRONT.npy'), allow_pickle=False, mmap_mode='r')[y0:y1,312:390]
    with ZipFile(frozen('rc21/chart_r2/out/CHART.npz')) as chart:
        west_parent = WestChart(chart, 'parent_halo_m', 1, (y0,y1))[y0:y1,312:390]
        west_fixed = WestChart(chart, 'fixed', 0, (y0,y1))[y0:y1,312:390]
    base = np.column_stack((west_parent, src['parent']))
    fixed = np.column_stack((west_fixed, src['context']))
    repair = 'pr21/repair_r2/out/REPAIR_'+case
    oracle = np.load(frozen(repair+'_HEIGHT.npy'), allow_pickle=False)
    bounds = journal.pack(frozen(repair+'_LIMITS.npz'))
    old = read(frozen(repair+'.json'))
    s_report = read(scope.S/(size+'_readback.json'))
    require(s_report['passed'] and s_report['archived_placement'] == receipt['archived_front'], 'S witness differs')
    first = scope.DIRECTORY/(size+'_r1')/'out'
    resuming = out != first

    def build_front():
        require(not resuming, 'Resume tried to rebuild the saved front')
        return front, dict(reused_attempt=25), {}

    def build_plain():
        # Only this comparison fixture supplies the archived crop forest and parent-panel inputs.
        observed = {}
        with journal.route_graft(None, None, observed, src['raw_reference']), \
             patch.object(producer, 'district_metric_noise', return_value=(src['noise'],manifest['noise_geometry'])), \
             patch.object(producer, 'district_control_distance', return_value=src['distance_m']), \
             patch.object(producer, 'district_latlon_geometry', return_value=(None,geo)):
            height, stages, generation = network_entry('network_first_native')(
                src['base'], np.zeros_like(src['context']), src['context'], src['ports'], opts['targets'],
                enabled=True, metric_frame=frame, seed=cfg['seed'], taper_m=opts['taper_m'],
                pit_repair_parent_m=src['parent'], construction=dict(form=FORM, raise_relief_factor=2.,
                max_lower_m=opts['max_lower_m']))
        compare_bits('PLAIN', height, oracle)
        for field in ('lower','upper'):
            compare_bits(field+'_m', stages[field+'_m'], bounds[field])
        require(generation['method'] == 'network_first_native' and generation['constructor'] == old['constructor']
                and observed['bounded_forest'] == old['forest'], 'Method, constructor or crop forest differs')
        record = dict(native_float64_output=True, secondary_delta_applied=False,
                      repair=generation['constructor']['native_pit_repair'], method=generation['method'],
                      producer=producer.__name__, parent_array_sha256=crop['arrays_sha256']['parent'])
        return height, record, {key+'.npy':stages[key] for key in ('lower_m','upper_m')}

    jobs = {FRONT: build_front, PLAIN: build_plain}
    result = {}
    for name in (('restart',) if resuming else ('forward','reverse','interrupted')):
        folder = out/name
        folder.mkdir()
        s_order = name if name != 'interrupted' else 'restart'
        reference = s_report['orders'][s_order]['components']
        def saved(district):
            field = 'FRONT' if district == FRONT else 'PLAIN'
            ref = scope.S/reference[district]['file']
            compare_bits(name+' '+field, np.load(folder/(field+'.npy'), allow_pickle=False),
                         np.load(ref, allow_pickle=False))
            require(digest(folder/(field+'.npy')) == reference[district]['sha256'], field+' NPY identity differs')
            if name == 'interrupted':
                require(district == FRONT, 'Interruption missed first front commit')
                raise SavedFront

        if resuming:
            checkpoint = first/'interrupted'
            identities = read(first/'RESULT.json')['orders']['interrupted']['files']
            require(set(identities) == {p.name for p in checkpoint.iterdir()} == {'FRONT.npy','FRONT.json'},
                    'Interrupted journal must contain exactly the saved front')
            for filename, identity in identities.items():
                copyfile(checkpoint/filename, folder/filename)
                require(digest(folder/filename) == digest(checkpoint/filename) == identity, 'Front copy differs')
        order = (PLAIN, FRONT) if name in ('reverse','restart') else (FRONT, PLAIN)
        try:
            panels, _, built = dispatch_with_inputs(journal.dispatch_saved, control, receipt, folder, jobs,
                                                    order=order, resume=resuming, on_saved=saved)
        except SavedFront:
            result[name] = dict(built=[FRONT], files={p.name:digest(p) for p in folder.iterdir()})
            continue
        require(name != 'interrupted' and built == ([PLAIN] if resuming else list(order)), 'Unexpected dispatch')
        joined = journal.join_panels(panels, base, fixed)
        if name != 'forward':
            compare_bits(name+' assembled', joined, np.load(first/'forward/JOINED.npy', allow_pickle=False))
        journal.retain(folder/'JOINED.npy', joined)
        result[name] = dict(built=built, files={p.name:digest(p) for p in folder.iterdir()})
    return dict(passed=True, case=case, replay_input=receipt, orders=result, archived_placement=receipt['archived_front'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for key in ('root','work','out'):
        parser.add_argument('--'+key, required=True, type=Path)
    args = parser.parse_args()
    args.out.mkdir()
    try:
        write_new_json(args.out/'RESULT.json', run(args.root, args.work, args.out))
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(), encoding='utf8')
        raise
