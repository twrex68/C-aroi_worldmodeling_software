"""Trace both analytical fields from saved heights, controls and D8 receivers."""
import argparse
import json
import math
from pathlib import Path

import numpy as np
from scipy import ndimage
import cearoi_metric_v1 as planet
from world_model.district_descriptors_v5 import generated_metric_summary
from world_model.safe_io import file_identity, load_json, resolve_asset

HERE = Path(__file__).resolve().parent


def check(folder, profile):
    place = folder / 'out/terrain/journal'
    record = load_json(place / 'commit-000001.json')
    blob = resolve_asset(place, record['blob']['path'])
    assert file_identity(blob) == {key: record['blob'][key] for key in ('bytes', 'sha256')}
    state = record['state']
    frame = state['profile']['metric_frame']
    with np.load(blob, allow_pickle=False) as fields:
        z, base, receiver, ports, mask, low, high, authored, boundary = (
            fields[k] for k in ('height_m', 'baseline_m', 'receiver', 'outlets','measurement_mask',
                                'lower_m','upper_m','authored_fixed','context_fixed'))
    n = frame['H']
    assert z.shape == (n, n) and n in (257, 509)
    assert np.isfinite(z).all() and authored.sum() == 1 and boundary.sum() == 4 * n - 4
    assert np.array_equal(z[authored | boundary], base[authored | boundary])
    assert (low <= z).all() and (z <= high).all()
    assert np.array_equal(np.where(ports)[0], np.full(n, n-1))
    unserved = (z <= ndimage.minimum_filter(z, size=3, mode='constant', cval=np.inf)) & ~ports
    assert not unserved.any()
    indices = np.arange(z.size)
    nonport = ~ports.ravel()
    parents = receiver.ravel().copy()
    src, dest = indices[nonport], parents[nonport]
    assert np.all((0 <= dest) & (dest < z.size))
    assert np.all(np.abs(src // n - dest // n) <= 1) and np.all(np.abs(src % n - dest % n) <= 1)
    assert np.all(z.ravel()[dest] < z.ravel()[src])
    parents[~nonport] = indices[~nonport]
    for _ in range(z.size.bit_length()):
        parents = parents[parents]
    assert ports.ravel()[parents].all()
    measured = generated_metric_summary(z, mask, frame)
    assert measured['complete_contributor_support']
    values = {k: measured['metrics'][k] for k in profile['referee_ranges']}
    for key, val in values.items():
        np.testing.assert_allclose(val, state['measurements']['final'][key], rtol=1e-11, atol=1e-12)
    gates = {k: lo <= values[k] <= hi for k, (lo, hi) in profile['referee_ranges'].items()}
    assert all(gates.values()) == state['all_reference_ranges_met']
    assert state['mixture']['comparison_ranges'] == profile['referee_ranges']
    weighted = {k: np.average([s['measurements'][k] for s in profile['examples'].values()],
                              weights=[s['weight'] for s in profile['examples'].values()])
                for k in profile['referee_ranges']}
    for key, value in weighted.items():
        np.testing.assert_allclose(value, state['generation']['targets'][key], rtol=1e-13)
    pitch_y = 1000 * planet.KM_PER_DEG * frame['dlat_deg']
    south = frame['lat_n'] - n * frame['dlat_deg']
    pitch_x = 1000 * planet.KM_PER_DEG * math.cos(math.radians(south)) * frame['dlon_deg']
    assert 49 < pitch_x <= 50 and 49 < pitch_y <= 50
    return dict(cells=z.size, fixed=int((authored | boundary).sum()), measured_interior=int(mask.sum()),
                all_drain=True, unintended_sinks=int(unserved.sum()), declared_ports=int(ports.sum()),
                fully_supported_measures=values, in_registered_range=gates, shape=list(z.shape),
                meridional_span_km=pitch_y * (n - 1) / 1000, height_payload_sha256=record['blob']['sha256'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for name in ('root', 'work', 'out'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    profile = load_json(args.root / 'ChatGPT/world_model/profiles/level_plain_registered_ranges_v2.json')
    # Read only completed terrain journals, including an earlier measured miss if present.
    records = {p.name: check(p, profile) for p in sorted(HERE.iterdir())
               if p.name.startswith(('small_r', 'large_r')) and (p/'out/PLAIN.json').is_file()}
    assert {r['shape'][0] for r in records.values()} == {257, 509}
    (args.out / 'CHECK.json').write_text(json.dumps(records, indent=2) + '\n', encoding='utf-8')
