"""One bounded existing-construction test; no production implementation change.

Reproduce saved canyon input first. Stop on any required failure. Exactly one
uniform-arrival-weight control and four native evolution calls are permitted.
"""
import csv
import gc
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import scipy
import numba

from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
from world_model.safe_io import file_identity


def require(path, expected):
    actual = file_identity(Path(path))
    assert actual == {k: expected[k] for k in ('bytes', 'sha256')}, f'Identity mismatch: {path}'
    return actual


def main(a):
    started = time.monotonic()
    assert declared.record()['declaration']['no_world_region']
    round_dir = Path(__file__).parent
    freeze = json.loads((round_dir/'INPUTS.json').read_bytes())
    for relative, expected in freeze['sources'].items():
        require(a.root/relative, expected)
    registry = a.root/'ChatGPT/world_model/obligations/REGISTRY.json'
    registry_before = file_identity(registry)
    saved = a.root/'ChatGPT/world_model/evidence/cr02/readback_r4/out/saved-canyon'
    require(saved/'BUILD.json', freeze['saved_build'])
    build = json.loads((saved/'BUILD.json').read_bytes())
    require(saved/'terrain.npz', build['terrain'])
    with np.load(saved/'terrain.npz', allow_pickle=False) as package:
        saved_initial = package['initial'].copy()
    confirmation = json.loads((a.root/'ChatGPT/world_model/evidence/fvcheck02/REFERENCE_CONFIRMATION.json').read_bytes())
    assert confirmation['reference_binding_resolved'] is True
    catalog=json.loads((a.root/'ChatGPT/world_model/approved_constructions/lp_f3_v5.json').read_bytes())
    store=Path('F:/LP-terrain')
    require(store/catalog['approval']['path'],catalog['approval']['identity'])
    require(store/catalog['reference_view']['path'],catalog['reference_view']['identity'])
    display_proof=json.loads((a.root/'ChatGPT/world_model/evidence/fvcheck02/display_r1/out/DISPLAY-CHECK.json').read_bytes())
    assert display_proof['pixel_exact'] is True
    assert display_proof['terrain_identity']==catalog['approval']['identity']
    assert display_proof['approved_reference_identity']==catalog['reference_view']['identity']
    for relative,expected in display_proof['renderer_sources'].items():
        require(a.root/relative,expected)
    from world_model import terrain_inherited as inherited
    from world_model import terrain_structure as structure
    from world_model.terrain_history import NativeLandscape
    from world_model.terrain_lateral import retreat

    def progress(phase):
        (a.out/'PROGRESS.json').write_text(json.dumps(dict(phase=phase, elapsed_seconds=time.monotonic()-started))+'\n', encoding='utf-8')

    progress('Reproducing full-context baseline; no controls or process arms started')
    axis = np.arange(769)*50.-3200.
    x, y = np.meshgrid(axis, axis)
    crop = np.s_[64:-64, 64:-64]
    body = inherited.construct('canyon_mesa', x, y, seed=17)
    initial = body['bedrock']+body['soil']
    baseline = initial[crop].copy()
    max_difference = float(np.max(np.abs(baseline-saved_initial)))
    # Exact at the stored float64 precision: never widen after a failure.
    reproduction = dict(status='PASS' if np.array_equal(baseline, saved_initial) else 'FAIL',
                        maximum_absolute_difference_m=max_difference,
                        unequal_cells=int(np.count_nonzero(baseline != saved_initial)),
                        shape=[641,641], full_shape=[769,769], pitch_m=50)
    (a.out/'BASELINE-CHECK.json').write_text(json.dumps(reproduction,indent=2)+'\n',encoding='utf-8')
    assert reproduction['status'] == 'PASS', 'Baseline reproduction failed; all other arms stopped'
    del saved_initial
    source_dir = a.out/'SOURCE'
    for relative, expected in freeze['sources'].items():
        destination = source_dir/relative
        destination.parent.mkdir(parents=True,exist_ok=True)
        destination.write_bytes((a.root/relative).read_bytes())
        require(destination, expected)
    np.savez_compressed(a.out/'BASELINE-BODY.npz', **{key:body[key] for key in (
        'bedrock','soil','strata_datum','displacement','strength','uplift_rate','cap_contact')})
    surfaces = {'baseline':baseline}

    progress('Uniform-arrival-weight control; rock, contacts and courses unchanged')
    raw_body = structure.construct('canyon_mesa', x, y, seed=17)
    for key in ('soil','strata_datum','displacement','strength','uplift_rate','cap_contact'):
        np.testing.assert_array_equal(raw_body[key],body[key])
    distance, floor, _, _ = inherited._arrival(x,y,np.ones_like(body['strength']),'canyon_mesa')
    control_bed = np.minimum(raw_body['bedrock'], inherited._canyon_height(distance,floor,raw_body))
    assert np.isfinite(control_bed).all() and np.all(control_bed <= raw_body['bedrock'])
    surfaces['uniform_arrival'] = (control_bed+body['soil'])[crop].copy()
    del raw_body, distance, floor, control_bed
    gc.collect()

    fixed = np.zeros(x.shape,bool)
    fixed[[0,-1],:] = True
    fixed[:,[0,-1]] = True
    parameters = body['parameters']
    results = {}
    total_steps = 0
    for name, steps, bank_enabled in (
        ('full_1000',[1000.],True),
        ('full_2x500',[500.,500.],True),
        ('no_bank_1000',[1000.],False),
    ):
        progress('Process arm '+name)
        model = NativeLandscape(body['bedrock'],body['soil'],spacing_m=50.,
            datum_m=body['strata_datum'],displacement_m=body['displacement'],
            strength=body['strength'],fixed=fixed,outlets=fixed,
            cap_contact_m=body['cap_contact'],cap_strength=parameters['cap_strength'],
            layer_spacing_m=parameters['layer_spacing_m'],cap_thickness_m=22.)
        np.testing.assert_array_equal(model.surface_m,initial)
        episodes=[]
        for dt in steps:
            residual = model.evolve(dt,
                uplift_m_per_year=body['uplift_rate']*.25,
                erodibility=parameters['erodibility'],diffusivity=parameters['diffusivity'],
                weathering_m_per_year=parameters['weathering'],
                settling_velocity_m_per_year=parameters['settling_velocity'],runoff_m_per_year=1.,
                threshold_cells=16.,critical_slope=parameters['critical_slope'],failure_rate_per_year=.00012)
            bank_events = retreat(model,dt,lateral_k=1.e-5) if bank_enabled else 0
            residual = model.check()
            np.testing.assert_array_equal(model.surface_m[fixed],initial[fixed])
            episodes.append(dict(duration_years=dt,solid_residual_m3=residual,bank_events=int(bank_events)))
            total_steps += 1
        assert model.time_years == 1000.
        surfaces[name] = model.surface_m[crop].copy()
        model.save(a.out/(name+'-restart.npz'))
        results[name] = dict(steps=episodes,bank_retreat_enabled=bank_enabled,
            minimum_m=float(model.surface_m.min()),maximum_m=float(model.surface_m.max()),
            range_of_change_m=[float(np.min(surfaces[name]-baseline)),float(np.max(surfaces[name]-baseline))])
        del model
        gc.collect()
    assert total_steps == 4
    progress('All required numerical arms complete; exporting fixed sections and exact F3 display')
    np.savez_compressed(a.out/'SURFACES.npz', **surfaces)
    # Fixed north-south transects through the first principal course stations.
    sections=[]
    with (a.out/'SECTIONS.csv').open('w',encoding='utf-8',newline='') as stream:
        writer=csv.writer(stream)
        writer.writerow(['station_x_m','course_y_m','northing_m','case','elevation_m','northward_slope_m_per_m'])
        for station_x,course_y in ((10800.,10100.),(16700.,11900.),(23100.,15400.)):
            column=int(round(station_x/50.))
            lo=int(round((course_y-3250.)/50.));hi=lo+131
            northing=np.arange(lo,hi)*50.
            section=dict(station_x_m=station_x,course_y_m=course_y,northing_m=northing.tolist(),profiles={},widths_at_200m_above_course_floor_m={})
            for name,z in surfaces.items():
                profile=z[lo:hi,column]
                assert len(profile)==131
                slope=np.gradient(profile,50.)
                for yy,zz,ss in zip(northing,profile,slope):
                    writer.writerow([station_x,course_y,yy,name,float(zz),float(ss)])
                section['profiles'][name]=profile.tolist()
                center=65
                floor_m=float(profile[center-5:center+6].min())
                threshold=floor_m+200.
                left=np.flatnonzero(profile[:center]>=threshold)
                right=np.flatnonzero(profile[center+1:]>=threshold)
                width=None
                if len(left) and len(right):
                    width=float((center+1+right[0]-left[-1])*50.)
                section['widths_at_200m_above_course_floor_m'][name]=width
            sections.append(section)
    (a.out/'SECTIONS.json').write_text(json.dumps(dict(
        section_definition='Fixed north-south lines through the existing first-course stations, not claimed perpendicular to every bend',
        width_definition='Nearest crossings of local course floor +200m; floor is minimum within 250m of nominal course. Diagnostic only, not an acceptance threshold; null means unbracketed.',
        sections=sections),indent=2)+'\n',encoding='utf-8')
    report=dict(status='NUMERICAL_ARMS_COMPLETE',baseline_reproduction=reproduction,
        native_spacing_m=50,full_shape=[769,769],visible_shape=[641,641],seed=17,
        model_updates=total_steps,process_cases=results,source_differences_from_historical_r5=freeze['historical_source_differences'],
        numerical_interpreter=sys.executable,versions=dict(python=sys.version,numpy=np.__version__,scipy=scipy.__version__,numba=numba.__version__),
        inputs=freeze,elapsed_seconds_before_render=time.monotonic()-started,
        acceptance=False,production_propagation=False)
    (a.out/'TEST.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    subprocess.run([freeze['gis_python'],'-B',str(round_dir/'render.py'),
        '--root',str(a.root),'--work',str(a.work),'--out',str(a.out)],check=True)
    for relative,expected in freeze['sources'].items():
        require(a.root/relative,expected)
    assert file_identity(registry)==registry_before
    report.update(status='COMPLETE_BOUNDED_COMPONENT_TEST',registry_unchanged=registry_before,
                  total_worker_seconds=time.monotonic()-started,
                  comparison=file_identity(a.out/'COMPARISON.png'),
                  morphology='Pending actual inspection; no component replacement or terrain approval inferred')
    (a.out/'TEST.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    progress('Complete; no further updates authorized')
    print('Completed exactly four model updates and one diagnostic construction control',flush=True)


if __name__=='__main__':
    dispatch(main)
