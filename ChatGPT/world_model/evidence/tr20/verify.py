"""Replay the original TA-033 witness on both producer versions, including the morphology gate."""
import argparse
import hashlib
import json
import traceback
from pathlib import Path

import numpy as np


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def verify(root):
    import l3_plains_stage_v152 as previous
    import l3_plains_stage_v153 as corrected
    from world_model.district_carver import assess_generated_morphology
    from world_model.district_descriptors_v5 import generated_metric_summary
    from world_model.tests.test_witness_construction import raw_oracle

    evidence = root / 'ChatGPT/world_model/evidence'
    fixture = evidence / 'bf14/baseline_r1/out'
    config = json.loads((fixture / 'CONFIG.json').read_bytes())
    historical = json.loads((evidence / 'lf20/probe_r1/out/REPORT.json').read_bytes())
    profile = root / 'ChatGPT/world_model/profiles/level_plain_registered_ranges_v1.json'
    assert digest(profile) == historical['registered_profile_sha256']
    ranges = json.loads(profile.read_bytes())['referee_ranges']
    assert digest(fixture / 'INPUTS.npz') == config['inputs_sha256']
    with np.load(fixture / 'INPUTS.npz', allow_pickle=False) as inputs:
        base, authored, context, ports = (inputs[key] for key in ('height_m', 'authored_fixed', 'context_fixed', 'outlets'))
    seed = config['seed']
    saved = next(row for row in historical['rows'] if row['seed'] == seed and row.get('texture') == 0.2)
    construction = dict(form='plains_level_interior_v1', raise_relief_factor=2.0,
                        max_lower_m=historical['max_lower_m'])
    args = dict(metric_frame=config['frame'], seed=seed, taper_m=config['taper_m'], enabled=True,
                construction=construction)
    old_height, old_stages, old = previous.carve_reference_district_network_first_form(
        base, authored, context, ports, historical['targets'], **args)
    height, stages, new = corrected.carve_reference_district_network_first_form(
        base, authored, context, ports, historical['targets'], **args)
    assert set(old_stages) == set(stages)
    for a, b in [(height, old_height)] + [(stages[k], old_stages[k]) for k in stages]:
        assert a.shape == b.shape and a.dtype == b.dtype and a.tobytes() == b.tobytes()
    changed = {k for k in set(old) | set(new) if old.get(k) != new.get(k)}
    assert changed == {'conditioning_applied', 'final_conditioning_raises', 'lifted_pits', 'breached_cells'}
    assert new['lifted_pits'] == new['constructor']['lifted_pits'] == saved['checks']['lifted'] == 49
    assert new['breached_cells'] == new['constructor']['breached_cells'] == saved['checks']['breached'] == 4
    assert new['conditioning_applied'] is True and new['final_conditioning_raises'] == 49
    distance = corrected.district_control_distance(authored, context, config['frame'])
    summary = generated_metric_summary(height, distance >= config['taper_m'], config['frame'])
    gate = assess_generated_morphology(summary['metrics'], ranges,
                                       complete_support=summary['complete_contributor_support'])
    assert summary['metrics'] == saved['referee'] and gate['passed'] == saved['gate_passed'] == True
    assert raw_oracle(height, ports) == height.size
    return dict(passed=True, seed=seed, cells=height.size, equal_stage_fields=sorted(stages),
                height_sha256=hashlib.sha256(height.tobytes()).hexdigest(), gates=gate,
                changed_report_fields=sorted(changed), lifted_pits=new['lifted_pits'],
                breached_cells=new['breached_cells'], fixture_sha256=config['inputs_sha256'],
                ranges_sha256=digest(profile), production_authorized=new['production_authorized'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for key in ('root', 'work', 'out'):
        parser.add_argument('--' + key, type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir()
    args.work.mkdir()
    try:
        result = verify(args.root)
        (args.out / 'VERIFY.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    except Exception:
        (args.out / 'FAILURE.txt').write_text(traceback.format_exc(), encoding='utf-8')
        raise
