"""Close the bathymetry review after incorporating live rev 2 / R29 changes.

Preserves the initial inventory and first completion check. Writes only new
documentation evidence below ChatGPT; no production terrain is loaded.
"""
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'ChatGPT/physical_model/outputs/bathymetry_reference_review_20260920_01'
DOC = ROOT / 'ChatGPT/CEAROI_BATHYMETRIC_DETAIL_PROPOSAL_2026-09-20.md'
SNAP = OUT / 'completion_source_snapshot_v2'
SNAP.mkdir(exist_ok=False)
inventory = json.loads((OUT / 'bathymetry_reference_inventory_v1.json').read_text(encoding='utf-8'))
body = DOC.read_text(encoding='utf-8')

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

supplement = {}
for relative in ['CEAROI_TERRAIN_DETAIL_PROPOSAL_2026-09-20.md',
                 'AUTHOR_RULINGS_2026-09-20_R29.md',
                 'CEAROI_CURRENT_STATE_MANIFEST.md']:
    source = ROOT / relative
    target = SNAP / relative
    data = source.read_bytes()
    with target.open('xb') as stream:
        stream.write(data)
    supplement[relative] = hashlib.sha256(data).hexdigest()

references = []
for item in inventory['reference_images']:
    path = ROOT / 'Review/3rd party Reference images' / item['filename']
    with Image.open(path) as im:
        dimensions = list(im.size)
    references.append({'id': item['id'], 'filename': item['filename'],
                       'unchanged': sha(path) == item['sha256'],
                       'dimensions_match': dimensions == [item['width'], item['height']]})

sources = []
for relative, expected in inventory['project_source_sha256'].items():
    current = ROOT / relative
    snapshot = OUT / 'source_snapshot' / relative
    sources.append({'path': relative,
                    'original_snapshot_intact': snapshot.is_file() and sha(snapshot) == expected,
                    'live_matches_initial': current.is_file() and sha(current) == expected,
                    'live_matches_completion': current.is_file() and sha(current) == supplement.get(relative, expected)})

links = sorted(set(re.findall(r'\]\(<([^>]+)>\)', body)))
local_links = [{'path': link, 'exists': Path(link).exists()} for link in links]
families = re.findall(r'^\| (B\d{2}) \|', body, re.MULTILINE)
image_rows = re.findall(r'^\| (BREF-\d{2}) ', body, re.MULTILINE)
source_folder_names = sorted(path.name for path in (ROOT / 'Review/3rd party Reference images').iterdir() if path.is_file())
with Image.open(OUT / 'bathymetry_reference_contact_sheet_v1.jpg') as im:
    contact_size = list(im.size)

report = {
    'verified_utc': datetime.now(timezone.utc).isoformat(),
    'scope': 'Documentation and evidence verification only; no numerical marine-model validation',
    'document': str(DOC.relative_to(ROOT)),
    'document_sha256': sha(DOC),
    'word_count_approximate': len(body.split()),
    'reference_folder_file_count': len(source_folder_names),
    'reference_folder_files': source_folder_names,
    'feature_families': families,
    'feature_catalogue_complete': families == [f'B{i:02d}' for i in range(1, 26)],
    'reference_table_complete': image_rows == [f'BREF-{i:02d}' for i in range(1, 9)],
    'references': references,
    'initial_source_integrity': sources,
    'completion_source_sha256': supplement,
    'local_links': local_links,
    'contact_sheet_dimensions': contact_size,
    'completion_update': 'Rev 2 and R29 read and incorporated; top manifest pointer repair acknowledged; authorized three marine proofs retained; optional later cases separated.',
    'preserved_earlier_check': 'proposal_completion_v1.json describes the pre-R29 draft, retained as history.',
}
report['documentation_checks_pass'] = all([
    report['feature_catalogue_complete'], report['reference_table_complete'],
    all(item['unchanged'] and item['dimensions_match'] for item in references),
    all(item['original_snapshot_intact'] and item['live_matches_completion'] for item in sources),
    all(item['exists'] for item in local_links),
    all(sha(ROOT / relative) == expected for relative, expected in supplement.items()),
    contact_size == [1280, 2080],
    '\ufffd' not in body,
])
with (OUT / 'proposal_completion_v2.json').open('x', encoding='utf-8') as stream:
    json.dump(report, stream, indent=2, ensure_ascii=False)
print(json.dumps({key: report[key] for key in ['documentation_checks_pass',
    'word_count_approximate', 'reference_folder_file_count', 'feature_catalogue_complete',
    'reference_table_complete', 'contact_sheet_dimensions', 'completion_update']}, indent=2, ensure_ascii=False))
print(json.dumps({'local_link_count': len(local_links), 'reference_count': len(references),
    'initial_snapshot_count': len(sources), 'completion_snapshot_count': len(supplement),
    'missing_links': [item['path'] for item in local_links if not item['exists']]}, ensure_ascii=False))
if not report['documentation_checks_pass']:
    raise SystemExit(1)
