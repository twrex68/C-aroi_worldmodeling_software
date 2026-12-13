"""Build actual three-family native terrain from persistent material/history.

These are complete manufactured development landscapes, not LP placements,
detail targets or accepted terrain. Real district dispatch remains held.
"""
import dataclasses
import json
import shutil
import time
from pathlib import Path

import numpy as np

from world_model.obligations import declared
from world_model.safe_io import file_identity
from world_model.terrain_history import NativeLandscape
from world_model.terrain_lateral import retreat
from world_model.terrain_structure import construct
from world_model.evidence.wa33.common import dispatch


def main(a):
    assert declared.record()['declaration']['no_world_region']
    config = json.loads((a.out.parents[1]/'BUILD_CONFIG.json').read_bytes())[a.out.parent.name]
    family, size, dt = config['family'], config['size'], config['step_years']
    spacing = 50.
    coordinate = np.arange(size)*spacing+config.get('origin_m', 0.)
    x, y = np.meshgrid(coordinate, coordinate)
    factory = construct
    if config.get('inherited_body'):
        from world_model.terrain_inherited import construct as inherited
        factory = inherited
    body = factory(family, x, y, seed=config.get('seed', 17))
    p = body['parameters']
    fixed = np.zeros(x.shape, bool)
    fixed[[0, -1], :] = True
    fixed[:, [0, -1]] = True
    model = NativeLandscape(body['bedrock'], body['soil'], spacing_m=spacing,
        datum_m=body['strata_datum'], displacement_m=body['displacement'],
        strength=body['strength'], fixed=fixed, outlets=fixed,
        cap_contact_m=body['cap_contact'], cap_strength=p['cap_strength'],
        layer_spacing_m=p['layer_spacing_m'],
        cap_thickness_m=22. if family == 'canyon_mesa' else 0.)
    initial = model.surface_m.copy()
    if config.get('resume_job'):
        predecessor = a.out.parents[1]/config['resume_job']/'out'
        prior = json.loads((predecessor/'BUILD.json').read_bytes())
        assert prior['family'] == family and prior['shape'] == list(x.shape)
        assert file_identity(predecessor/'restart.npz') == prior['restart']
        model = NativeLandscape.load(predecessor/'restart.npz')
    source = a.out/'SOURCE'
    source.mkdir()
    identities = {}
    names = ['terrain_history.py', 'terrain_structure.py', 'terrain_lateral.py',
             'terrain_basins.py', 'evidence/nh119/build.py']
    if config.get('inherited_body'):
        names.append('terrain_inherited.py')
    for name in names:
        path = a.root/'ChatGPT/world_model'/name
        target = source/Path(name).name
        shutil.copyfile(path, target)
        identities[name] = file_identity(target)
    history = []
    started = time.perf_counter()
    # Histories are reduced effective forcing, not claimed geological dates.
    # Each phase inherits the entire previous material and drainage state.
    phases = config.get('phases', [
        dict(years=160000., uplift=.25, runoff=1.),
        dict(years=240000., uplift=1., runoff=1.2),
        dict(years=100000., uplift=.3, runoff=.85)])
    for phase_index, phase in enumerate(phases):
        count = int(np.ceil(phase['years']/dt))
        step = phase['years']/count
        for index in range(count):
            residual = model.evolve(step,
                uplift_m_per_year=body['uplift_rate']*phase['uplift'],
                erodibility=p['erodibility'], diffusivity=p['diffusivity'],
                weathering_m_per_year=p['weathering'],
                settling_velocity_m_per_year=p['settling_velocity'],
                runoff_m_per_year=phase['runoff'], threshold_cells=16.,
                critical_slope=p['critical_slope'], failure_rate_per_year=.00012)
            retreat(model, step, lateral_k=1.e-5 if family != 'hill_plain' else 2.e-5)
            if model.surface_m.max() > initial.max()+5000.:
                raise AssertionError('Runaway local pile exceeds the manufactured body/forcing envelope')
            if index % 25 == 0 or index == count-1:
                row = dict(phase=phase_index, step=index, years=model.time_years,
                    residual_m3=residual, elapsed_seconds=time.perf_counter()-started,
                    minimum_m=float(model.surface_m.min()), maximum_m=float(model.surface_m.max()),
                    cover_p99_max_m=np.percentile(model.cover_m, [99, 100]).tolist(),
                    **dataclasses.asdict(model.ledger))
                history.append(row)
                (a.out/'HISTORY.json').write_text(json.dumps(history, indent=2)+'\n')
                print(family, int(model.time_years), round(row['elapsed_seconds'], 2), flush=True)
        model.save(a.out/('phase-%d.npz'%phase_index))
    model.route(phases[-1]['runoff'])
    model.save(a.out/'restart.npz')
    crop = config.get('crop_cells', 0)
    inside = np.s_[crop:-crop, crop:-crop] if crop else np.s_[:, :]
    visible_coordinate = coordinate[crop:-crop] if crop else coordinate
    np.savez_compressed(a.out/'terrain.npz', elevation=model.surface_m[inside],
        initial=initial[inside], bedrock=model.bedrock_m[inside], cover=model.cover_m[inside],
        displacement=model.displacement_m[inside], material_coordinate=model.material_coordinate_m[inside],
        drainage_area_m2=model.drainage_area_m2[inside], strength=model.resistance()[inside],
        water_stage=model.water_stage_m[inside], water_storage=model.water_storage_m3[inside],
        x=visible_coordinate, y=visible_coordinate, spacing_m=spacing)
    record = dict(schema='native-history-family-build-v1', family=family,
        manufactured_landscape=True, actual_terrain=True, native_spacing_m=spacing,
        shape=list(x.shape), visible_shape=list(model.surface_m[inside].shape),
        physical_halo_cells=crop, config=config, body=body['metadata'], parameters=p,
        sources=identities, registry=declared.record()['registry_sha256'],
        phases=phases, history=history, final_solid_balance_m3=model.check(),
        elapsed_seconds=time.perf_counter()-started,
        terrain=file_identity(a.out/'terrain.npz'), restart=file_identity(a.out/'restart.npz'),
        visual_qualified=False, author_accepted=False, propagation_allowed=False)
    (a.out/'BUILD.json').write_text(json.dumps(record, indent=2, allow_nan=False)+'\n')


if __name__ == '__main__':
    dispatch(main)
