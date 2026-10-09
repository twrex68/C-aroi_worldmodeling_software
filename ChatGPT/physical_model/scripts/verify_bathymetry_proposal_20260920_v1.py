"""Verify the documentation package without changing terrain or source evidence."""
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'ChatGPT/physical_model/outputs/bathymetry_reference_review_20260920_01'
DOC = ROOT / 'ChatGPT/CEAROI_BATHYMETRIC_DETAIL_PROPOSAL_2026-09-20.md'
inventory = json.loads((OUT / 'bathymetry_reference_inventory_v1.json').read_text(encoding='utf-8'))
body = DOC.read_text(encoding='utf-8')

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

references = []
for item in inventory['reference_images']:
    path = ROOT / 'Review/3rd party Reference images' / item['filename']
    references.append({'id': item['id'], 'filename': item['filename'],
                       'unchanged': path.is_file() and sha(path) == item['sha256']})

sources = []
for relative, expected in inventory['project_source_sha256'].items():
    current = ROOT / relative
    snapshot = OUT / 'source_snapshot' / relative
    sources.append({'path': relative,
                    'snapshot_matches_inventory': snapshot.is_file() and sha(snapshot) == expected,
                    'current_matches_reviewed_source': current.is_file() and sha(current) == expected})

links = re.findall(r'\]\(<([^>]+)>\)', body)
local_links = [{'path': link, 'exists': Path(link).exists()} for link in links]
families = re.findall(r'^\| (B\d{2}) \|', body, re.MULTILINE)
image_rows = re.findall(r'^\| (BREF-\d{2}) ', body, re.MULTILINE)
expected_families = [f'B{i:02d}' for i in range(1, 26)]
expected_images = [f'BREF-{i:02d}' for i in range(1, 9)]
required_artifacts = ['bathymetry_reference_contact_sheet_v1.jpg', 'bathymetry_reference_inventory_v1.json']

report = {
    'verified_utc': datetime.now(timezone.utc).isoformat(),
    'scope': 'Documentation, source integrity and link verification only; no terrain or marine simulation tests',
    'document': str(DOC.relative_to(ROOT)),
    'document_sha256': sha(DOC),
    'word_count_approximate': len(body.split()),
    'feature_families': families,
    'feature_catalogue_complete': families == expected_families,
    'reference_table_complete': image_rows == expected_images,
    'reference_integrity': references,
    'source_integrity': sources,
    'local_links': local_links,
    'artifacts_present': {name: (OUT / name).is_file() for name in required_artifacts},
    'global_8192_equatorial_spacing_km': 2 * 3.141592653589793 * 10509 / 8192,
    'solver_1024_equatorial_spacing_km': 2 * 3.141592653589793 * 10509 / 1024,
    'minith_40_miles_km': 40 * 1.609344,
    'float32_2048_square_mib': 2048 * 2048 * 4 / 1024 ** 2,
}
report['documentation_checks_pass'] = all([
    report['feature_catalogue_complete'], report['reference_table_complete'],
    all(item['unchanged'] for item in references),
    all(item['snapshot_matches_inventory'] for item in sources),
    all(item['exists'] for item in local_links),
    all(report['artifacts_present'].values()),
])
report['source_changes_since_review'] = [item['path'] for item in sources if not item['current_matches_reviewed_source']]
target = OUT / 'proposal_completion_v1.json'
with target.open('x', encoding='utf-8') as stream:
    json.dump(report, stream, indent=2, ensure_ascii=False)
print(json.dumps({key: report[key] for key in [
    'documentation_checks_pass', 'word_count_approximate', 'source_changes_since_review',
    'feature_catalogue_complete', 'reference_table_complete',
    'global_8192_equatorial_spacing_km', 'solver_1024_equatorial_spacing_km',
    'minith_40_miles_km', 'float32_2048_square_mib',
]}, indent=2, ensure_ascii=False))
print(json.dumps({'missing_links': [item['path'] for item in local_links if not item['exists']]}, ensure_ascii=False))
if not report['documentation_checks_pass']:
    raise SystemExit(1)
