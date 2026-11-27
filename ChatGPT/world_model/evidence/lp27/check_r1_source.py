"""Recalculate D-113 limits and weights from each site's full frame and geographic halves."""
import argparse
import csv
from hashlib import sha256
import json
from math import fsum, isclose
from pathlib import Path

from world_model.obligations.declared import record
from world_model.obligations.registry_lib import UNCARRIED


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes().decode('utf-8-sig'))


def verify(root):
    model = root / 'ChatGPT/world_model'
    here = model / 'evidence/lp27'
    previous = here.parent / 'rr27'
    manifest = read(here / 'BINDING_INPUTS.json')
    registry = model / 'obligations/REGISTRY.json'
    assert manifest['registry_sha256'] == digest(registry) == record()['registry_sha256']
    assert manifest['prior_manifest_sha256'] == digest(previous / 'BINDING_INPUTS.json')
    for path, expected in manifest['files'].items():
        assert digest(root / path) == expected, path
    rows = {row['obligation_id']: row for row in read(registry)['obligations']}
    carry = read(here / 'CARRY_OVER_LP.json')
    prior_carry = read(previous / 'CARRY_OVER_LP.json')
    assert carry['rows'] == prior_carry['rows'] and carry['registry_sha256'] == digest(registry)
    assert carry['prior_inventory_sha256'] == digest(previous / 'CARRY_OVER_LP.json')
    outstanding = {key for key, row in rows.items()
                   if row['status'] == 'CURRENT' and 'lp' in row['sheets'] and row['carrier'] in UNCARRIED}
    assert outstanding == {row['obligation_id'] for row in carry['rows']}
    row = rows['OBL-D113-LEVEL-PLAIN-SCALARS']
    assert row['status'] == 'CURRENT' and row['carrier'] == 'STANDING_RULE' and row['sheets'] == ['lp']
    assert (root / row['source_file']).read_text(encoding='utf-8').splitlines()[row['source_line'] - 1] == '> ' + row['author_verbatim']
    with registry.with_suffix('.csv').open(newline='', encoding='utf-8') as stream:
        projected, = [item for item in csv.DictReader(stream) if item['obligation_id'] == row['obligation_id']]
    assert projected['values'] == '; '.join(row['values']) and projected['decision'] == row['decision']
    assert projected['source_file'] == row['source_file'] and int(projected['source_line']) == row['source_line']
    profile = read(root / row['carrier_evidence'])
    assert profile['decision_id'] == row['source_id'] == 'D-113'
    assert profile['scientific_acceptance'] is False
    source = {}
    for name, ref in profile['lineage'].items():
        assert digest(root / ref['path']) == ref['sha256']
        if ref['path'].endswith('.json'):
            source[name] = read(root / ref['path'])
    bare = source['bare_earth_bank']['examples']
    surface = source['surface_measurements']['sites']
    examples = profile['examples']
    assert len(bare) == 4 and len(surface) == 3 and set(examples) == set(bare) | set(surface)
    for key, item in examples.items():
        if key in bare:
            assert (item['source_kind'], item['weight']) == ('DTM', 1.0)
            assert item['area_km2'] == bare[key]['area_km2'] and item['frame'] == bare[key]['frame']
        else:
            assert (item['source_kind'], item['weight'], item['mask']) == ('DSM', 0.5, 'treeless')
            assert item['area_km2'] == surface[key]['treeless']['eligible_area_km2']
            assert item['source_evidence'] == surface[key]['contract']['source_evidence']
        assert 1000 <= item['area_km2'] <= 5000
    area = fsum(row['area_km2'] for row in examples.values())
    assert area >= 10000 and isclose(area, profile['eligible_area_km2'], rel_tol=1e-15)
    scores = {}
    for metric in source['previous_profile']['referee_ranges']:
        parts = {site: survey['conditioning_ranges'][metric]['parts'] for site, survey in bare.items()}
        parts.update({site: survey['treeless'][metric]['parts'] for site, survey in surface.items()})
        for site, values in parts.items():
            assert set(values) == {'full', 'north', 'south', 'west', 'east'}
            assert values['full'] == examples[site]['measurements'][metric]
        all_values = [value for site in parts.values() for value in site.values()]
        limits = [min(all_values), max(all_values)]
        mean = (fsum(parts[site]['full'] for site in bare)
                + 0.5 * fsum(parts[site]['full'] for site in surface)) / 5.5
        assert limits == profile['referee_ranges'][metric]
        assert isclose(mean, profile['typical_values'][metric], rel_tol=1e-15)
        scores[metric] = dict(registered_limits=limits, weighted_mean=mean, source_measurements=len(all_values))
    assert set(scores) == set(profile['referee_ranges']) == set(profile['typical_values'])
    return dict(status='PASS', author_words=row['author_verbatim'], registry_sha256=digest(registry),
                profile_sha256=digest(root / row['carrier_evidence']), measured_area_km2=area, verified_measures=scores,
                weights={key: example['weight'] for key, example in examples.items()}, carried_lp_controls=len(outstanding),
                manifest_files_verified=len(manifest['files']))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(__doc__)
    for name in ('root', 'out', 'work'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    summary = verify(args.root)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / 'CHECK.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')
