"""Read-only mechanism diagnosis: three-cell operator and saved final terrain."""
import json
from pathlib import Path

import numpy as np

from world_model.evidence.wa33.common import dispatch, write
from world_model.obligations import declared
from world_model.safe_io import file_identity
from world_model.terrain_history import _route, _incise


def main(a):
    assert declared.record()['declaration']['no_world_region']
    inputs = json.loads((Path(__file__).parent/'INPUTS.json').read_bytes())
    for name, identity in inputs.items():
        assert file_identity(a.root/name) == identity, name
    z = np.full((3, 3), 200.)
    z[1, 1], z[1, 0], z[2, 1] = 100., 0., 99.
    fixed = np.ones(z.shape, bool)
    fixed[1, 1] = False
    zero, one = np.zeros(z.shape), np.ones(z.shape)
    graph = _route(z, fixed, 1., one)
    args = (z, z, zero, zero, zero, one, np.full(z.shape, np.inf),
            0., 0., 1., .7, fixed, np.zeros(z.shape, bool), *graph, one, 100., 0.)
    unbounded = _incise(*args)
    limited = _incise(*args, np.full(z.shape, np.nan))
    assert unbounded[1, 1] < 2. and limited[1, 1] == 99.
    result = dict(dry_two_receiver_case=dict(start_m=100., receiver_heights_m=[0.,99.],
        wet_cells=0, without_optional_water_head_m=float(unbounded[1,1]),
        with_all_nan_water_head_m=float(limited[1,1]),
        default_lowering_m=float(100.-unbounded[1,1]),
        coupled_lowering_m=float(100.-limited[1,1]),
        interpretation='Highest dry receiver limits incision even with no wet boundary'))
    path = a.root/'ChatGPT/world_model/evidence/fr02/candidate_r1/out/LATEST-COMPLETE-50m.npz'
    with np.load(path, allow_pickle=False) as data:
        z = data['bedrock_m']+data['cover_m']
        fixed, wet = data['fixed'], np.isfinite(data['water_stage_m'])
    # Reproduce the wall bridge's routing/status roles on the FINAL saved bed.
    # This is not a reconstruction of every pre-event state in the history.
    r, f, distances, _, _, _ = _route(z, fixed, 50., np.zeros(z.shape))
    ids = np.arange(z.size)
    safe = np.where(r >= 0, r, ids[:, None])
    slopes = np.maximum(0., (z.ravel()[:,None]-z.ravel()[safe])/distances)
    primary = safe[ids, f.argmax(axis=1)]
    inside = np.zeros(z.shape, bool)
    inside[64:-64,64:-64] = True
    steep_dry_editable = (~fixed & ~wet & inside).ravel() & (slopes.max(axis=1) > 1.)
    critical = np.unique(primary[steep_dry_editable])
    blocked = fixed.ravel()[critical]
    result['final_surface_wall_status_screen'] = dict(
        steep_dry_editable_donors=int(steep_dry_editable.sum()),
        distinct_potential_critical_receivers=int(len(critical)),
        fixed_receivers_excluded_by_component=int(blocked.sum()),
        editable_receivers=int((~blocked).sum()),
        scope='Final saved 32 km interior; slope>reference friction. Not historical event counts/probabilities')
    result['terrain_generated'] = False
    write(a.out/'DIAGNOSIS.json', result)
    for name, identity in inputs.items():
        assert file_identity(a.root/name) == identity, name


if __name__ == '__main__':
    dispatch(main)
