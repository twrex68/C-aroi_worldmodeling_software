"""Register the D-113 decision from the exact seven-site measurement proposal."""
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
MODEL = HERE.parents[1]
ROOT = MODEL.parents[1]
OLD = HERE.parent / 'rr27'
REGISTRY = MODEL / 'obligations/REGISTRY.json'
PROFILE = MODEL / 'profiles/level_plain_registered_ranges_v2.json'
RULING = HERE / 'RULING.md'
OBLIGATION = 'OBL-D113-LEVEL-PLAIN-SCALARS'
EVIDENCE = {
    'bare_earth_bank': ('evidence/lb19/measure_r2/out/LEVEL_BANK.json',
                        '22da746df0c7246eec6a2c1cacd6997152d2dbf264d99c5f0fec741a07bd62c3'),
    'surface_measurements': ('evidence/sg27/measure_r2/out/SCALARS.json',
                             '24aa34b799ceb71a87b235f029e6ee3d33701fb3223302e9768dc7cbf4bc045f'),
    'independent_verification': ('evidence/sg27/verify_r1/out/CHECK.json',
                                 'cbbed0e6345e3612231546663d8e38b9f1b5257283bcb83bc2582836cff057e0'),
    'previous_profile': ('profiles/level_plain_registered_ranges_v1.json',
                         '7166563779e6c1dfed7b663fd48127803d60415ef87582a04e87bec8e9990568'),
}
sys.path.insert(0, str(ROOT / 'ChatGPT/terrain_registry_review_20261125/checks'))
from record_lp_routes import write_registry


def load(path):
    return json.loads(path.read_bytes().decode('utf-8-sig'))


def save(path, value):
    payload = (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n').encode()
    if path.exists():
        if path.read_bytes() != payload:
            raise ValueError(f'Existing registration differs at {path}')
    else:
        path.write_bytes(payload)


def identity(path):
    return {'path': path.relative_to(ROOT).as_posix(), 'sha256': sha256(path.read_bytes()).hexdigest()}


def make_profile():
    lineage = {'author_ruling': identity(RULING)}
    sources = {}
    for label, (relative, expected) in EVIDENCE.items():
        path = MODEL / relative
        lineage[label] = identity(path)
        assert lineage[label]['sha256'] == expected, path
        sources[label] = load(path)
    comparison = sources['surface_measurements']
    check = sources['independent_verification']
    previous = sources['previous_profile']
    assert check['status'] == 'PASS' and check['source_sha256'] == lineage['surface_measurements']['sha256']
    assert previous['referee_ranges'] == comparison['registered']
    ranges = check['proposed_ranges']
    assert ranges == comparison['seven_site_observed_ranges']
    typicals = {metric: check['typical_values_by_relative_DSM_weight'][metric]['0.5'] for metric in ranges}
    examples = {}
    for site, item in sources['bare_earth_bank']['examples'].items():
        examples[site] = dict(title=item['title'], source_kind='DTM', weight=1.0,
                              area_km2=item['area_km2'], frame=item['frame'],
                              measurements={key: item['conditioning_ranges'][key]['parts']['full'] for key in ranges})
    for site, item in comparison['sites'].items():
        treeless = item['treeless']
        examples[site] = dict(title=item['title'], source_kind='DSM', weight=0.5,
                              area_km2=treeless['eligible_area_km2'], mask='treeless',
                              source_evidence=item['contract']['source_evidence'],
                              measurements={key: treeless[key]['parts']['full'] for key in ranges})
    return dict(schema='level-plain-registered-ranges-v2', decision_id='D-113', registered_date='2026-11-27',
                district_class='level_interior_plain', measurement_use='level_plain_scalar_comparison',
                referee_ranges=ranges, typical_values=typicals, examples=examples, lineage=lineage,
                eligible_area_km2=check['areas_sum_km2'],
                construction='Class limits span all seven full frames and their geographic halves. '
                             'Typical values are the weighted means of the seven full-frame measurements.',
                observed_not_registered=previous['observed_not_registered'],
                limitations=['Surface model weights encode source confidence. Absolute vertical error is unknown.',
                             'Dated land-cover screening leaves uncertainty from smaller works and vegetation.',
                             'Shape and Earth-seed uses require their separate full-grade qualification.'],
                scientific_acceptance=False)


def register():
    assert identity(OLD / 'BINDING_INPUTS.json')['sha256'] == (
        '2636aee03a75498db64da2b2c1dede27dc70d2c7cffc8065721c749b517bf4ad')
    prior = load(OLD / 'BINDING_INPUTS.json')
    prior_carry = load(OLD / 'CARRY_OVER_LP.json')
    assert prior_carry['registry_sha256'] == prior['registry_sha256']
    assert prior['files'][identity(OLD / 'CARRY_OVER_LP.json')['path']] == identity(OLD / 'CARRY_OVER_LP.json')['sha256']
    profile = make_profile()
    doc = load(REGISTRY)
    rows = {row['obligation_id']: row for row in doc['obligations']}
    if OBLIGATION not in rows and identity(REGISTRY)['sha256'] != prior['registry_sha256']:
        raise ValueError('Reconcile intervening registry changes before adding D-113')
    line, = [i for i, text in enumerate(RULING.read_text(encoding='utf-8').splitlines(), 1) if text.startswith('> ')]
    quote = RULING.read_text(encoding='utf-8').splitlines()[line - 1][2:]
    control = identity(RULING)['path']
    profile_path = PROFILE.relative_to(ROOT).as_posix()
    row = dict(obligation_id=OBLIGATION, source_id='D-113', date='2026-11-27', sheets=['lp'],
               place='LP land bound to the level interior plain class',
               decision='Use the seven-site class limits. Give each tree-screened survey half the influence '
                        'of each bare-earth survey when computing typical values.',
               values=[f'{key} {bounds[0]} to {bounds[1]}' for key, bounds in profile['referee_ranges'].items()]
                      + ['DTM weight 1.0', 'tree-screened DSM weight 0.5'],
               source_file=control, source_line=line, author_verbatim=quote, status='CURRENT', amended_by=None,
               status_reason='Supersedes the D-50 four-site numeric limits for this class. D-40 class scope '
                             'and D-95 shape and seed qualification continue.',
               carrier='STANDING_RULE', carrier_evidence=profile_path,
               locator=dict(type='bbox', yxyx=[0,0,7572,8192],
                            note='LP-wide lookup for a class-conditional rule. Apply only to level interior plain.'),
               named_artifacts=[profile_path, profile['lineage']['independent_verification']['path']],
               cited_in_governing=['D-40','D-50','D-95','D-113'])
    if OBLIGATION in rows and rows[OBLIGATION] != row:
        raise ValueError('Existing D-113 row differs from its ruling')
    save(PROFILE, profile)
    if OBLIGATION not in rows:
        doc['obligations'].append(row)
        write_registry(doc)
    registry_hash = identity(REGISTRY)['sha256']
    carry_path = HERE / 'CARRY_OVER_LP.json'
    save(carry_path, dict(prior_carry, registry_sha256=registry_hash,
                          prior_inventory_sha256=identity(OLD / 'CARRY_OVER_LP.json')['sha256'],
                          prior_rows_retained=len(prior_carry['rows'])))
    files = {**prior['files'], **{ref['path']: ref['sha256'] for ref in profile['lineage'].values()}}
    for path in (PROFILE, carry_path):
        ref = identity(path)
        files[ref['path']] = ref['sha256']
    save(HERE / 'BINDING_INPUTS.json', dict(prior, registry_sha256=registry_hash,
         prior_manifest_sha256=identity(OLD / 'BINDING_INPUTS.json')['sha256'], files=files,
         level_plain_scalar_profile=identity(PROFILE)))
    with REGISTRY.with_suffix('.csv').open(encoding='utf-8', newline='') as stream:
        printed, = [record for record in csv.DictReader(stream) if record['obligation_id'] == OBLIGATION]
    assert printed['decision'] == row['decision'] and printed['source_line'] == str(line)
    print('Registered', OBLIGATION, 'profile', identity(PROFILE)['sha256'], 'registry', registry_hash)


if __name__ == '__main__':
    register()
