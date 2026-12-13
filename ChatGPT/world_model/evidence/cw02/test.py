"""One authorized wall/body candidate. No evolution, repairs or tuning loop."""
import gc
import json
from pathlib import Path
import subprocess
import sys
import time

import numpy as np

from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
from world_model.safe_io import file_identity


def require(path, identity):
    assert file_identity(Path(path)) == identity, 'Frozen input mismatch: '+str(path)


def connections(surface):
    """Existing native downhill routing; two principal-course witnesses only."""
    from world_model.terrain_history import _route
    outlets = np.zeros(surface.shape, bool)
    outlets[[0, -1], :] = True
    outlets[:, [0, -1]] = True
    graph = _route(surface, outlets, 50., np.ones_like(surface))
    receivers, fractions = graph[:2]
    primary = receivers[np.arange(surface.size), np.argmax(fractions, axis=1)]
    result = []
    for xx, yy in ((32900., 18100.), (32900., 23700.)):
        row, col = (int(round((v+3200.)/50.)) for v in (yy, xx))
        node = row*surface.shape[1]+col
        count = 0
        while primary[node] >= 0:
            other = int(primary[node])
            assert surface.ravel()[other] < surface.ravel()[node]
            node = other
            count += 1
            assert count < surface.size
        terminal = divmod(node, surface.shape[1])
        result.append(dict(start_xy_m=[xx, yy], terminal_row_col=list(terminal),
                           links=count, reaches_west_receiver=terminal[1] == 0))
    return result


def main(a):
    started = time.monotonic()
    assert declared.record()['declaration']['no_world_region']
    round_dir = Path(__file__).parent
    freeze = json.loads((round_dir/'INPUTS.json').read_bytes())
    for name, identity in freeze['sources'].items():
        require(a.root/name, identity)
    for name, identity in freeze['rulings'].items():
        require(a.root/name, identity)
    catalog = json.loads((a.root/'ChatGPT/world_model/approved_constructions/lp_f3_v5.json').read_bytes())
    for field in ('approval', 'reference_view'):
        require(Path('F:/LP-terrain')/catalog[field]['path'], catalog[field]['identity'])
    confirmation = json.loads((a.root/'ChatGPT/world_model/evidence/fvcheck02/REFERENCE_CONFIRMATION.json').read_bytes())
    assert confirmation['reference_binding_resolved'] is True
    saved = a.root/'ChatGPT/world_model/evidence/cr02/readback_r4/out/saved-canyon'
    require(saved/'BUILD.json', freeze['saved_build'])
    build = json.loads((saved/'BUILD.json').read_bytes())
    require(saved/'terrain.npz', build['terrain'])
    with np.load(saved/'terrain.npz', allow_pickle=False) as data:
        saved_initial = data['initial'].copy()
    from world_model import terrain_inherited as inherited
    from world_model import terrain_structure as structure

    def progress(phase):
        (a.out/'PROGRESS.json').write_text(json.dumps(dict(phase=phase, elapsed_seconds=time.monotonic()-started))+'\n', encoding='utf-8')

    progress('Exact default baseline reproduction, before candidate')
    axis = np.arange(769)*50.-3200.
    x, y = np.meshgrid(axis, axis)
    crop = np.s_[64:-64, 64:-64]
    legacy = inherited.construct('canyon_mesa', x, y, seed=17)
    baseline = legacy['bedrock']+legacy['soil']
    checks = dict(baseline_exact=np.array_equal(baseline[crop], saved_initial),
                  baseline_max_error_m=float(np.max(np.abs(baseline[crop]-saved_initial))))
    (a.out/'CHECKS.json').write_text(json.dumps(checks, indent=2)+'\n', encoding='utf-8')
    assert checks['baseline_exact'], 'Default baseline reproduction failed; candidate stopped'
    del saved_initial
    routes = {'baseline': connections(baseline)}
    (a.out/'CONNECTIONS.json').write_text(json.dumps(routes, indent=2)+'\n', encoding='utf-8')
    assert all(r['reaches_west_receiver'] for r in routes['baseline']), 'Baseline receiving check failed; stop'

    progress('Single whole-wall candidate; no erosion or floor repair')
    candidate = inherited.construct('canyon_mesa', x, y, seed=17, canyon_profile='body_shoulder_v1')
    raw = structure.construct('canyon_mesa', x, y, seed=17)
    after = candidate['bedrock']+candidate['soil']
    for key in ('soil', 'strata_datum', 'displacement', 'strength', 'uplift_rate', 'cap_contact', 'principal_corridor_mask'):
        np.testing.assert_array_equal(legacy[key], candidate[key])
    for key in ('soil', 'strata_datum', 'displacement', 'strength', 'uplift_rate', 'cap_contact'):
        np.testing.assert_array_equal(raw[key], candidate[key])
    assert candidate['parameters'] == legacy['parameters'] == raw['parameters']
    protected = legacy['principal_corridor_mask'].copy()
    protected[:3, :] = protected[-3:, :] = True
    protected[:, :3] = protected[:, -3:] = True
    np.testing.assert_array_equal(after[protected], baseline[protected])
    assert np.isfinite(after).all()
    assert np.all(candidate['bedrock'] <= raw['bedrock'])
    removal = raw['bedrock']-candidate['bedrock']
    assert np.all(removal >= 0.)
    assert candidate['metadata']['inherited_removed_rock_m3'] == float(np.sum(removal)*2500.)
    assert candidate['metadata']['inherited_maximum_lowering_m'] == float(removal.max())
    routes['candidate'] = connections(after)
    (a.out/'CONNECTIONS.json').write_text(json.dumps(routes, indent=2)+'\n', encoding='utf-8')
    assert all(r['reaches_west_receiver'] for r in routes['candidate']), 'Candidate receiving check failed; stop'
    checks.update(finite=True, material_fields_exact=True, parameters_exact=True,
                  principal_floors_exact=True, outer_three_cell_collar_exact=True,
                  no_excavation_above_original_body=True, inherited_removal_accounted=True,
                  principal_receiving_connections=True, transient_updates=0,
                  visible_changed_cells=int(np.count_nonzero(after[crop] != baseline[crop])),
                  visible_height_change_m=[float((after[crop]-baseline[crop]).min()), float((after[crop]-baseline[crop]).max())])
    (a.out/'CHECKS.json').write_text(json.dumps(checks, indent=2)+'\n', encoding='utf-8')
    np.savez_compressed(a.out/'SURFACES.npz', baseline=baseline[crop], candidate=after[crop])
    np.savez_compressed(a.out/'CONSTRUCTION.npz', **{key:candidate[key] for key in (
        'bedrock', 'soil', 'strata_datum', 'displacement', 'strength', 'uplift_rate', 'cap_contact', 'principal_corridor_mask')})
    report = dict(status='NUMERICAL_CHECKS_PASS_DISPLAY_PENDING', seed=17,
                  full_shape=[769, 769], visible_shape=[641, 641], spacing_m=50.,
                  visible_center_span_m=[32000., 32000.], raster_outer_extent_m=[32050., 32050.],
                  candidate_count=1, transient_updates=0, checks=checks,
                  numerical_python=sys.executable, inputs=freeze,
                  baseline_metadata=legacy['metadata'], candidate_metadata=candidate['metadata'],
                  acceptance=False, production_propagation=False)
    (a.out/'TEST.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    del legacy, candidate, raw, baseline, after, x, y, removal
    gc.collect()
    progress('Exporting full native window and checking confirmed F3 pixels')
    subprocess.run([freeze['gis_python'], '-B', str(round_dir/'render.py'),
                    '--root', str(a.root), '--work', str(a.work), '--out', str(a.out)], check=True)
    for name, identity in freeze['sources'].items():
        require(a.root/name, identity)
    for name, identity in freeze['rulings'].items():
        require(a.root/name, identity)
    for field in ('approval', 'reference_view'):
        require(Path('F:/LP-terrain')/catalog[field]['path'], catalog[field]['identity'])
    report.update(status='CHECKS_PASS_VISUAL_REVIEW_REQUIRED', rulings_unchanged=True,
                  elapsed_worker_seconds=time.monotonic()-started,
                  morphology='Unqualified; reject if this merely rounds the existing ribbons')
    (a.out/'TEST.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    progress('Stopped after one candidate; visual review required')
    print('One wall/body candidate completed; no further variant or production authorized', flush=True)


if __name__ == '__main__':
    dispatch(main)
