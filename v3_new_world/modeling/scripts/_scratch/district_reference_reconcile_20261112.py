"""Reassess saved collection metadata, without new acquisition or qualification.

REUSE CHECK: district_snapshot_r7's saved ID/readback inventory and the A1
confirmed-frame registration. Extend their reporting against the new goals;
do not reread terrain arrays or turn raw window counts into qualified banks.
"""
from collections import defaultdict
from pathlib import Path
import argparse
import hashlib
import json
import io
import unittest
from world_model.production_readiness import audit_manifest
from world_model.tools.run_contract_tests_v5 import check_dependencies

R = Path(__file__).resolve().parents[4]
B = R / 'ChatGPT/world_model/evidence/LP_R04_20261025'
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
ap = argparse.ArgumentParser(); ap.add_argument('--out', type=Path, required=True)
out = ap.parse_args().out; out.mkdir()
snapshot_path = B / 'district_snapshot_r7_20261111/out/SNAPSHOT.json'
inventory_path = B / 'district_inventory_20261110/out/INVENTORY.json'
approval_path = B / 'a1_selection_confirmation_20261112/out/APPROVAL.json'
snapshot, inventory, approval = map(read, (snapshot_path, inventory_path, approval_path))
roster = {row['id']: row for row in inventory['rows']}
banks, sources = {}, []
for source in snapshot['sources']:
    ident = source['id']; entry = source['best_readback']; row = roster[ident]
    bank = banks.setdefault(row['bank'], dict(raw_examples=0, raw_size_candidates=0,
        raw_too_small=0, raw_over_5000=0, raw_size_unknown=0, qualified_to_new_rule=0))
    raw_area = None
    if entry:
        path = R / entry['path']; assert sha(path) == entry['sha256']
        saved = read(path); bank['raw_examples'] += 1
        step = saved.get('spacing_m')
        if type(step) in (int, float) and step > 0:
            raw_area = saved['valid_cells'] * step ** 2 / 1e6
        field = ('raw_size_unknown' if raw_area is None else 'raw_too_small' if raw_area < 1000
                 else 'raw_over_5000' if raw_area > 5000 else 'raw_size_candidates')
        bank[field] += 1
    sources.append(dict(id=ident, bank=row['bank'], roster_region=row['roster_row'].get('region'),
        raw_numeric_area_proxy_km2=raw_area, readback=entry,
        compliant_representative_sample=False,
        reason='Raw numeric context needs qualified landscape area, transitions and geographic review.'))
areas = defaultdict(float)
for frame in approval['registered_frames']:
    areas[frame['source_id']] += frame['area_km2']
assert len(areas) == 8 and abs(sum(areas.values()) - 8133.145625) < 1e-6
large = {ident: area for ident, area in areas.items() if 1000 <= area <= 5000}
assert set(large) == {'nebraska_loess', 'kansas_west', 'georgia_plain', 'iowa_till'}
a1 = dict(historical_confirmed_mask_area_by_source_km2=dict(areas),
    historical_mask_total_km2=sum(areas.values()), size_eligible_mask_examples=large,
    size_eligible_mask_area_km2=sum(large.values()), size_eligible_mask_continents=['North America'],
    minimum_additional_size_eligible_examples=max(0, 7-len(large)),
    minimum_additional_eligible_area_km2=max(0, 10000-sum(large.values())),
    qualified_to_new_rule=0,
    limitation='Historical accepted masks are not yet reviewed for the new landscape-transition contract; these are size screens only.')
report = dict(status='REFERENCE_GOALS_RECONCILED_NOT_NEW_QUALIFICATION',
    inputs=[dict(path=p.relative_to(R).as_posix(), sha256=sha(p)) for p in (snapshot_path, inventory_path, approval_path)],
    banks=banks, sources=sources, A1=a1, raw_collection_cutoff=snapshot['written_utc'],
    scope_banks=23, banks_certified_complete_to_new_rule=0,
    raw_area_method='Saved valid-cell count times nominal metre spacing squared. Includes context and possibly water/artifacts; not qualified area or a fresh GIS measurement.',
    acquisition=False, layouts=0, terrain_attempts=0)
(out/'REPORT.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
lines=['# Existing-bank screen against the 12 November goals', '', report['raw_area_method'], '',
    '| Bank | Raw examples | Numeric area 1,000-5,000 km2 | Below 1,000 | Above 5,000 | Area unknown | Newly qualified |',
    '|---|---:|---:|---:|---:|---:|---:|']
for bank, values in sorted(banks.items()):
    lines.append('| '+bank+' | '+' | '.join(str(values[k]) for k in ('raw_examples','raw_size_candidates','raw_too_small','raw_over_5000','raw_size_unknown','qualified_to_new_rule'))+' |')
lines += ['', 'A1 historical accepted masks:', '', '| Source | Accepted mask km2 | Within new size band |', '|---|---:|---|']
for ident, area in areas.items(): lines.append(f'| {ident} | {area:.6f} | {ident in large} |')
lines += ['', f'The four size-eligible A1 masks total {sum(large.values()):.6f} km2, all North America. At least three further size-eligible distinct regional examples and {10000-sum(large.values()):.6f} km2 remain before the count/area minimum, plus geographic, complexity and transition review. Expansion of a small existing example can supply its size deficit but does not create another example.', '', 'No bank is newly certified complete. The 22 other banks retain raw material only; source quality, representative area and continental feasibility remain unverified. Larger windows can be selected down without treating adjacent crops as distinct regions. Existing approvals and data remain intact.', '']
(out/'STATUS.md').write_text('\n'.join(lines), encoding='utf-8')
dependencies = check_dependencies(); assert all(row['available'] for row in dependencies)
stream = io.StringIO()
suite = unittest.defaultTestLoader.loadTestsFromName('world_model.tests.test_production_readiness')
result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
tests = dict(passed=result.wasSuccessful(), tests_run=result.testsRun,
    skipped=result.skipped, required_dependencies=dependencies, output=stream.getvalue())
(out/'FOCUSED_TESTS.json').write_text(json.dumps(tests, indent=2)+'\n', encoding='utf-8')
assert tests['passed'] and not tests['skipped'], stream.getvalue()
manifest = read(R/'ChatGPT/world_model/profiles/lp_production_manifest_v3.json')
(out/'READINESS.json').write_text(json.dumps(audit_manifest(manifest, R), indent=2)+'\n', encoding='utf-8')
print(json.dumps(dict(A1=a1, raw_examples=sum(v['raw_examples'] for v in banks.values()),
    raw_size_candidates=sum(v['raw_size_candidates'] for v in banks.values()), complete_banks=0,
    focused_tests=tests['tests_run']), indent=2))
