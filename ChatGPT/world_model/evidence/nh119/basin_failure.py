"""Recover the exact small water-balance failure from its retained restart."""
import json
from pathlib import Path
import numpy as np
from world_model import terrain_basins
from world_model.terrain_history import NativeLandscape
from world_model.terrain_lateral import retreat
from world_model.terrain_structure import construct
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch


def main(a):
    assert declared.record()['declaration']['no_world_region']
    original = terrain_basins.fill_spill
    captured = []
    def checked(z, outlets, supplied, **kwargs):
        try:
            return original(z, outlets, supplied, **kwargs)
        except AssertionError as exc:
            np.savez_compressed(a.out/'FAILED_BASIN.npz', elevation=z, outlets=outlets,
                supplied=np.broadcast_to(supplied, z.shape), storage=kwargs['storage_m3'])
            captured.append(str(exc))
            raise
    terrain_basins.fill_spill = checked
    prior = Path('F:/LP-terrain/ChatGPT/world_model/evidence/nh119/mountain_r1/out/phase-0.npz')
    model = NativeLandscape.load(prior)
    coordinate = np.arange(769)*50.-3200.
    x, y = np.meshgrid(coordinate, coordinate)
    body = construct('sharp_alpine', x, y, seed=43)
    p = body['parameters']
    for index in range(25):
        try:
            model.evolve(1000., uplift_m_per_year=body['uplift_rate'],
                erodibility=p['erodibility'], diffusivity=p['diffusivity'],
                weathering_m_per_year=p['weathering'],
                settling_velocity_m_per_year=p['settling_velocity'], runoff_m_per_year=1.2,
                threshold_cells=16., critical_slope=p['critical_slope'], failure_rate_per_year=.00012)
            retreat(model, 1000., lateral_k=1.e-5)
        except AssertionError:
            if not captured:
                raise
            (a.out/'REPRODUCED.json').write_text(json.dumps(dict(captured=True, step=index,
                time_years=model.time_years, failure=captured[-1]), indent=2)+'\n')
            return
    raise AssertionError('The retained failure did not reproduce')


if __name__ == '__main__':
    dispatch(main)
