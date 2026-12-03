"""Read saved fields/routes only; no constructor, evolution or terrain edits.

REUSE CHECK: cf02 retained all stages, source identities and failed witnesses.
Reuse terrain_history._route to examine the stipulated bed graph; inspect
stored hydraulic_receiver separately. No new flow engine or lake solve. The
two graph meanings must not be conflated. Primary research/reference review
is in the same round's findings; no reference heights are copied or fitted.
"""
import json
from pathlib import Path
import numpy as np
from numba import njit
from world_model.terrain_history import _route
from world_model.evidence.cw02.test import require
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared


@njit(cache=False)
def west_fraction(receivers, fractions, order, width):
    result = np.zeros(len(order))
    for node in order:
        if node % width == 0:
            result[node] = 1.
        else:
            for d in range(8):
                receiver = receivers[node, d]
                if receiver >= 0:
                    result[node] += fractions[node, d]*result[receiver]
    return result


def trace(receiver, start, shape, surface, stage):
    width = shape[1]
    node = int(start)
    seen = set()
    rises = []
    def head(n):
        value = stage.ravel()[n]
        return float(max(surface.ravel()[n], value)) if np.isfinite(value) else float(surface.ravel()[n])
    while node not in seen:
        seen.add(node)
        other = int(receiver[node])
        if other < 0 or other == node:
            break
        rises.append(head(other)-head(node))
        node = other
        assert len(seen) <= surface.size
    row, col = divmod(node, width)
    return dict(terminal_row_col=[row, col], links=len(seen)-1,
        terminal_xy_m=None, reaches_west=col == 0,
        reaches_perimeter=row in (0, shape[0]-1) or col in (0, shape[1]-1),
        cyclic=int(receiver[node]) in seen and int(receiver[node]) != node,
        largest_effective_head_rise_m=float(max(rises, default=0.)))


def main(a):
    assert declared.record()['declaration']['no_world_region']
    freeze = json.loads((Path(__file__).parent/'INPUTS-v2.json').read_bytes())
    for name, identity in freeze['files'].items():
        require(a.root/name, identity)
    rows = []
    for pitch, relative in freeze['stages']:
        with np.load(a.root/relative, allow_pickle=False) as p:
            z = p['bedrock_m']+p['cover_m']
            wet_stage, storage = p['water_stage_m'].copy(), p['water_storage_m3'].copy()
            hydraulic = p['hydraulic_receiver'].copy()
            fixed, outlets = p['fixed'].copy(), p['outlets'].copy()
            meta = json.loads(str(p['metadata']))
            np.testing.assert_array_equal(z[fixed], p['fixed_surface_m'])
        receivers, fractions, distances, order, area, discharge = _route(z, outlets, pitch, np.ones_like(z))
        primary = receivers[np.arange(z.size), fractions.argmax(axis=1)]
        fraction = west_fraction(receivers, fractions, order, z.shape[1])
        witnesses = []
        for xx, yy in ((32900., 18100.), (32900., 23700.)):
            r, c = (int(round((v+3200.)/pitch)) for v in (yy, xx))
            start = r*z.shape[1]+c
            bed_path = trace(primary, start, z.shape, z, wet_stage)
            tr, tc = bed_path['terminal_row_col']
            bed_path['terminal_xy_m'] = [tc*pitch-3200., tr*pitch-3200.]
            r0, r1 = max(0, tr-1), min(z.shape[0], tr+2)
            c0, c1 = max(0, tc-1), min(z.shape[1], tc+2)
            sl = np.s_[r0:r1, c0:c1]
            minimum_neighbor = z[sl].copy()
            minimum_neighbor[tr-r0, tc-c0] = np.inf
            spill_path = trace(hydraulic, tr*z.shape[1]+tc, z.shape, z, wet_stage)
            witnesses.append(dict(requested_start_xy_m=[xx, yy],
                sampled_start_xy_m=[c*pitch-3200., r*pitch-3200.],
                bed_route=bed_path, all_downhill_MFD_west_fraction=float(fraction[start]),
                terminal_surface_m=float(z[tr, tc]), terminal_fixed=bool(fixed[tr, tc]),
                terminal_water_stage_m=float(wet_stage[tr, tc]) if np.isfinite(wet_stage[tr, tc]) else None,
                terminal_storage_m3=float(storage[tr, tc]),
                minimum_neighbor_rise_m=float(minimum_neighbor.min()-z[tr, tc]),
                equal_height_neighbors=int(np.count_nonzero(minimum_neighbor == z[tr, tc])),
                terminal_3x3_surface_m=z[sl].tolist(),
                stored_hydraulic_path_from_terminal=spill_path))
        rows.append(dict(spacing_m=pitch, shape=list(z.shape),
            control_floor_exact=True, witnesses=witnesses,
            fixed_cells=int(fixed.sum()),
            fixed_corridor_distance_threshold_m=.76*np.sqrt(2.)*pitch,
            bank_events_from_prior_receipt=freeze['bank_events'][str(int(pitch))],
            statement='Stored hydraulic graph may predate final bank removal; no new hydraulic solve performed',
            development_years=meta['time_years']))
        del z, wet_stage, storage, hydraulic, fixed, outlets, receivers, fractions, distances, order, area, discharge, primary, fraction
    (a.out/'ROUTE-DIAGNOSIS.json').write_text(json.dumps(dict(
        status='READ_ONLY_SAVED_STAGE_DIAGNOSIS', stages=rows,
        no_terrain_updates=True, no_parameter_changes=True,
        coarse_witnesses_are_nearest_samples=True), indent=2)+'\n', encoding='utf-8')
    for name, identity in freeze['files'].items():
        require(a.root/name, identity)


if __name__ == '__main__':
    dispatch(main)
