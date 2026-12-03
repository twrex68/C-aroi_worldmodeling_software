"""One routing prerequisite job; failure prevents wall/candidate dispatch."""
import json
import time

import numpy as np

from world_model.terrain_basins import fill_spill
from world_model.evidence.rp02.exchange import interval_exchange
from world_model.evidence.wa33.common import dispatch, write
from world_model.obligations import declared
from world_model.safe_io import file_identity


def main(a):
    started = time.monotonic()
    assert declared.record()['declaration']['no_world_region']
    checks = []
    report = a.out/'CHECKS.json'

    def save(name, **values):
        checks.append(dict(name=name, passed=True, **values))
        write(report, dict(checks=checks, elapsed_seconds=time.monotonic()-started,
                           all_required_checks_passed=False))

    # Analytic bowl: one unit-area floor, sill=5. No water leaves below capacity.
    z = np.full((5, 5), 9.)
    z[0, 2], z[1, 2], z[2, 2] = 0., 5., 0.
    out = np.zeros(z.shape, bool)
    out[0, 2] = True
    added = np.zeros(z.shape)
    added[2, 2] = 2.
    zero = np.zeros(z.shape)
    before = z.copy()
    water = fill_spill(z, out, added, spacing_m=1.)
    flow = interval_exchange(z, out, added, zero, water)
    np.testing.assert_array_equal(z, before)
    assert water.storage_m3.sum() == 2. and flow.exported_m3 == 0.
    save('Partial lake stores finite supply without invented downstream flow', stored_m3=2.)

    # A subsequent 5 units fill the remaining 3-unit capacity and export 2.
    added[2, 2] = 5.
    previous = water.storage_m3.copy()
    water = fill_spill(z, out, added, spacing_m=1., storage_m3=previous)
    flow = interval_exchange(z, out, added, previous, water)
    assert water.storage_m3.sum() == 5. and abs(flow.exported_m3-2.) < 1.e-12
    save('Overflow discharge excludes retained water', exported_m3=flow.exported_m3)

    # Equal-head lake exits: the specified endpoint split survives accumulation.
    z = np.full((5, 7), 9.)
    z[2, 1:6] = [2., 2., 0., 2., 2.]
    out = np.zeros(z.shape, bool)
    out[2, 1] = out[2, 5] = True
    added = np.zeros(z.shape)
    added[2, 3] = 12.
    water = fill_spill(z, out, added, spacing_m=1.)
    shares = {15: .25, 19: .75}
    flow = interval_exchange(z, out, added, np.zeros(z.shape), water, port_shares=shares)
    assert flow.port_export_m3 == {15: 2.5, 19: 7.5}
    save('Configured divergent endpoint split', port_export_m3=flow.port_export_m3)

    # Dry plane: MFD has two nonzero downstream branches, not an SFD forest.
    y, x = np.mgrid[:5, :5]
    z = (x+y).astype(float)
    out = np.zeros(z.shape, bool)
    out[0, :] = out[:, 0] = True
    added = np.zeros(z.shape)
    added[3, 3] = 10.
    water = fill_spill(z, out, added, spacing_m=1.)
    flow = interval_exchange(z, out, added, np.zeros(z.shape), water)
    positive = (flow.edge_donor == 18) & (flow.edge_volume_m3 > 0.)
    assert positive.sum() == 3 and abs(flow.exported_m3-10.) < 1.e-12
    save('Dry slopes retain multiple flow paths', donor_branches=int(positive.sum()))

    # Two low basins fed by the same unprotected slope. Storage solver's raw
    # SFD catchments and MFD fractions must agree locally, not just in total.
    z = np.full((7, 7), 9.)
    z[0, 3], z[1, 3], z[2, 2], z[2, 3], z[2, 4], z[3, 3] = 0., 5., 0., 4., 0., 6.
    out = np.zeros(z.shape, bool)
    out[0, 3] = True
    added = np.zeros(z.shape)
    added[3, 3] = 2.
    water = fill_spill(z, out, added, spacing_m=1.)
    np.savez_compressed(a.out/'TWO-BASIN-INPUT.npz', bed_m=z, outlets=out,
                        supplied_m3=added, storage_m3=water.storage_m3, stage_m=water.stage_m)
    try:
        interval_exchange(z, out, added, np.zeros(z.shape), water)
    except Exception as exc:
        write(report, dict(checks=checks, all_required_checks_passed=False,
                           failed_check='Shared-slope MFD supply versus partial-basin storage',
                           failure_type=type(exc).__name__, failure=str(exc),
                           elapsed_seconds=time.monotonic()-started))
        raise
    save('Shared-slope MFD supply agrees with partial-basin storage')
    write(report, dict(checks=checks, all_required_checks_passed=True,
                      elapsed_seconds=time.monotonic()-started))


if __name__ == '__main__':
    dispatch(main)
