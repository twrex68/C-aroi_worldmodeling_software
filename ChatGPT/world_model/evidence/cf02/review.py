"""Read-only export of the saved FAILED candidate; never advances terrain.

Reuse ce02 native diagnostics, restart reader and original F3 renderer. The
numerical worker stopped at its required route check. This exports its saved
50 m state so the author receives the requested full-window comparison.
"""
import gc
import json
from pathlib import Path
import subprocess
import sys
import numpy as np
from world_model.evidence.wa33.common import dispatch
from world_model.evidence.cw02.test import require
from world_model.evidence.ce02.test import native_diagnostics
from world_model.obligations import declared
from world_model.safe_io import file_identity
from world_model.terrain_history import NativeLandscape


def main(a):
    assert declared.record()['declaration']['no_world_region']
    freeze = json.loads((Path(__file__).parent/'REVIEW-INPUTS.json').read_bytes())
    for name, identity in freeze['files'].items():
        require(a.root/name, identity)
    source = a.root/'ChatGPT/world_model/evidence/cf02/test_r1/out'
    model = NativeLandscape.load(source/'STAGE-50m.npz')
    assert model.spacing_m == 50. and model.shape == (769, 769)
    assert model.time_years == 12000. and model.ledger.episodes == 24
    np.testing.assert_array_equal(model.surface_m[model.fixed], model.fixed_surface_m)
    candidate = model.surface_m[64:-64, 64:-64].copy()
    diagnostics = native_diagnostics(model)
    np.savez_compressed(a.out/'DRAINAGE.npz', **{k:v[64:-64, 64:-64] for k,v in diagnostics.items()})
    baseline_path = a.root/'ChatGPT/world_model/evidence/cr02/readback_r4/out/saved-canyon/terrain.npz'
    with np.load(baseline_path, allow_pickle=False) as package:
        baseline = package['initial'].copy()
    assert candidate.shape == baseline.shape == (641, 641)
    np.savez_compressed(a.out/'SURFACES.npz', baseline=baseline, candidate=candidate)
    report = dict(status='FAILED_CONNECTION_CHECK_READ_ONLY_REVIEW',
        native_spacing_m=50, visible_shape=[641, 641], center_span_m=[32000, 32000],
        saved_candidate=file_identity(source/'STAGE-50m.npz'),
        fixed_surface_exact=True, required_connection_check_pass=False,
        accepted=False, production_propagation=False, additional_terrain_updates=0)
    del model, diagnostics, candidate, baseline
    gc.collect()
    subprocess.run([freeze['gis_python'], '-B', str(Path(__file__).parent/'review_render.py'),
                    '--root', str(a.root), '--work', str(a.work), '--out', str(a.out)], check=True)
    for name, identity in freeze['files'].items():
        require(a.root/name, identity)
    (a.out/'REVIEW.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    dispatch(main)
