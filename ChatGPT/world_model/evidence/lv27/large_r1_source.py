"""Build the two D-113 trial terrains through the registered district entry point."""
import argparse
import json
import math
from pathlib import Path
import traceback

import numpy as np
import cearoi_metric_v1 as planet
import l3_plains_stage_v153 as plains

from world_model.district_carver import NETWORK_FORM_CODE_PATHS, execute
from world_model.safe_io import file_identity, load_json


def build(root, work, out):
    n = 257 if out.parent.name.startswith('small_') else 509
    north = 40.270526427667654
    pitch_deg = .05 * .999999 / planet.KM_PER_DEG
    frame = dict(H=n, W=n, lat_n=north, lon_w=84., dlat_deg=pitch_deg,
                 dlon_deg=pitch_deg / math.cos(math.radians(north - n * pitch_deg)))
    east, northing, _ = plains.district_metric_chart(frame)
    radius = planet.RADIUS_KM * 1000.
    distance = radius * np.arcsin((northing - east) / (math.sqrt(2.) * radius))
    baseline = (300. + .000060 * distance).astype(np.float32)
    fixed = np.zeros(baseline.shape, bool)
    fixed[[0, -1], :] = True
    fixed[:, [0, -1]] = True
    ports = np.zeros_like(fixed)
    ports[-1] = True
    # A second protected height checks that the interior taper respects local controls.
    authored = np.zeros_like(fixed)
    authored[n // 3, n // 2] = True
    terrain = work / 'plane.npz'
    np.savez_compressed(terrain, height_m=baseline, authored_fixed=authored, context_fixed=fixed, outlets=ports)
    profile = root / 'ChatGPT/world_model/profiles/level_plain_registered_ranges_v2.json'
    targets = load_json(profile)['typical_values']

    def reference(path):
        return dict(path=path.relative_to(root).as_posix(), sha256=file_identity(path)['sha256'])

    request = dict(schema='district-carver-component-v3', generation_id='seven-site-plane-' + str(n),
                   world_id='fixture', inputs=dict(terrain=reference(terrain), level_plain=reference(profile)),
                   code={rel: file_identity(root / rel)['sha256'] for rel in NETWORK_FORM_CODE_PATHS},
                   spacing_m=50., height_datum='manufactured analytical plane', metric_frame=frame,
                   control_role='manufactured_component_fixture', seed=20261119, context_taper_m=1000.,
                   required_connections=[], connectivity=dict(method='network_first_form',
                       form='plains_level_interior_v1', raise_relief_factor=2.,
                       max_lower_m=1.55 * targets['relief_1km_mw_m']))
    request_path = work / 'request.json'
    request_path.write_text(json.dumps(request, indent=2) + '\n', encoding='utf-8')
    state = execute(request_path, root, out / 'terrain')
    assert state == execute(request_path, root, out / 'terrain', resume=True)
    assert state['generation']['targets'] == targets
    assert state['mixture']['comparison_ranges'] == load_json(profile)['referee_ranges']
    result = dict(shape=[n, n], status=state['status'], targets=targets,
                  resumed_exactly=True, controls=int((authored | fixed).sum()),
                  referees=state['morphology_gate']['comparisons'],
                  morphology_pass=state['all_reference_ranges_met'],
                  drainage_pass=state['generation']['component_drainage_pass'])
    (out / 'PLAIN.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for key in ('root', 'work', 'out'):
        parser.add_argument('--' + key, type=Path, required=True)
    args = parser.parse_args()
    for folder in (args.work, args.out):
        folder.mkdir(parents=True, exist_ok=True)
    try:
        build(args.root, args.work, args.out)
    except Exception:
        (args.out / 'FAILURE.txt').write_text(traceback.format_exc(), encoding='utf-8')
        raise
