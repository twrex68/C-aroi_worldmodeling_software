"""Exercise complete and windowed tributary requests through the ordinary district carver."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
import traceback

import numpy as np
from world_model.completion import canonical_bytes
from world_model.district_carver import execute
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json, resolve_asset

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'mr27'))
from current_inputs import verify_inputs

RETENTION_SHA256 = 'a100449926be18c7cc5a4d7246ddcf96b5359c9725a4ebe9888e2834b405bcdf'
REFERENCE_SHA256 = 'aab602b09615a6d51c39eb4b0614d0a60af52e4f96dddc627657c16bb0fce1b3'


def read_journal(folder):
    path = folder/'journal/commit-000001.json'
    record = load_json(path)
    assert record['signature'] == sha256(canonical_bytes(record['state'])).hexdigest()
    blob = record['blob']
    panel = resolve_asset(path.parent, blob['path'])
    assert file_identity(panel) == {k:blob[k] for k in ('bytes', 'sha256')}
    return record['state'], panel, file_identity(path)['sha256']


def run(args):
    data = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp', [0,0,7572,8192], root=data)
    current = verify_inputs()
    inventory = HERE.parent/'mr27/checkpoint/RETENTION.json'
    assert file_identity(inventory)['sha256'] == RETENTION_SHA256
    retained = {r['path']:r for r in load_json(inventory)['files']}
    recipe = HERE/'feeders_r1/out/FEEDERS.json'
    assert file_identity(recipe)['sha256'] == REFERENCE_SHA256
    reference = load_json(recipe)
    assert reference['source_registry_sha256'] == current['registry_sha256']
    case, = [row for row in reference['cases'] if row['case'] == 'd000']
    assert case['sheet'] == 'lp' and case['lake_stage_trial_m'] == 35.
    declared.require_inside('lp', case['native_bbox'], root=data)
    for key in ('journal', 'source_blob'):
        row = case[key]
        assert retained[row['path']]['sha256'] == file_identity(resolve_asset(args.root,row['path']))['sha256'] == row['sha256']
    old_state, old_panel, old_journal = read_journal((args.root/case['journal']['path']).parents[1])
    assert old_journal == case['journal']['sha256'] and old_panel == (args.root/case['source_blob']['path']).resolve()
    old_profile = old_state['request']
    assert old_state['stage_basis'] == 'engineering_trial' and old_profile['native_bbox'] is None
    assert old_profile['network']['sha256'] == current['files'][old_profile['network']['path']]
    network_file = resolve_asset(recipe.parent, case['archive']['path'])
    assert file_identity(network_file)['sha256'] == case['archive']['sha256']
    bounds = np.array(case['native_bbox'])
    center = case['scales'][0]['outlets'][0]['largest_feeder']['last_dry_yx']
    crop = np.r_[np.maximum(bounds[:2], np.subtract(center, 5)),
                 np.minimum(bounds[2:], np.add(center, 6))].tolist()
    cut = (slice(crop[0]-bounds[0], crop[2]-bounds[0]), slice(crop[1]-bounds[1], crop[3]-bounds[1]))
    cases = (('f', None, True), ('w', crop, True), ('p', crop, False))
    probes = []
    full = None
    for label, window, with_feeders in cases:
        profile = dict(old_profile, native_bbox=window)
        if with_feeders:
            profile['tributary_thresholds_km2'] = reference['thresholds_km2']
        profile_file = args.work/(label + '.json')
        profile_file.write_text(json.dumps(profile), encoding='utf-8')
        folder = args.out/label
        outcome = execute(profile_file, data, folder)
        state, panel, journal_sha = read_journal(folder)
        assert state == outcome and state['request'] == profile
        assert state['system_bbox'] == bounds.tolist() and state['native_bbox'] == (window or bounds.tolist())
        assert state['raw_drainage'] == old_state['raw_drainage']
        assert state['native_shore_contacts'] == old_state['native_shore_contacts']
        with np.load(panel,allow_pickle=False) as built, np.load(old_panel,allow_pickle=False) as old, \
                np.load(network_file,allow_pickle=False) as network:
            keys = set(old.files)
            for key in old.files:
                expected = old[key]
                if window is not None and key in ('surface_m','channel_id','eligible_land','catchment','raised_divide'):
                    expected = expected[cut]
                np.testing.assert_array_equal(built[key], expected, strict=True)
            if with_feeders:
                metadata = state['tributaries']
                assert metadata['scope'] == 'complete_native_system' and metadata['system_bbox'] == bounds.tolist()
                assert metadata['thresholds_km2'] == reference['thresholds_km2']
                assert metadata['measurements'] == {k:case[k] for k in metadata['measurements']}
                assert set(('dry_area_km2','scales','contributing_dry_cells')) <= metadata['measurements'].keys()
                prefix = metadata['array_prefix']
                for key in network.files:
                    np.testing.assert_array_equal(built[prefix+key], network[key], strict=True)
                    keys.add(prefix+key)
                if full is None:
                    full = metadata
                else:
                    assert metadata == full
                inside = ((network['node_yx'] >= crop[:2]) & (network['node_yx'] < crop[2:])).all(axis=1)
                assert 0 < inside.sum() < len(inside)
            else:
                assert 'tributaries' not in state
            assert set(built.files) == keys
        if label == 'w':
            restored = execute(profile_file, data, folder, resume=True)
            replay, _, replay_sha = read_journal(folder)
            assert restored == replay == state and replay_sha == journal_sha
            assert len(list((folder/'journal').glob('commit-*.json'))) == 1
        probes.append(dict(label=label, terrain_window=state['native_bbox'], network=with_feeders,
                           signed_journal_sha256=journal_sha, blob_sha256=file_identity(panel)['sha256'],
                           resume_replayed=label == 'w', checked_archive_fields=len(keys)))
    result = dict(status='PASS', sheet='lp', trial_stage_m=35., source_terrain_journal_sha256=old_journal,
                  complete_terrain_bounds=bounds.tolist(), previous_network_sha256=case['archive']['sha256'],
                  reference_summary_sha256=REFERENCE_SHA256, terrain_and_mouths_match_source=True,
                  coarse_and_fine_feeder_networks_match_source=True, probes=probes)
    (args.out/'ENTRY.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('root', 'work', 'out'):
        parser.add_argument('--'+key,type=Path,required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    try:
        run(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(), encoding='utf-8')
        raise
