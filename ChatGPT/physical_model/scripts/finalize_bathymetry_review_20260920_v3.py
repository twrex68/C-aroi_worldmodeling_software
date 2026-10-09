"""Add three late references and verify the final eleven-image proposal.

All outputs use new filenames; originals and earlier review evidence are retained.
"""
import hashlib
import json
import math
import re
import textwrap
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'ChatGPT/physical_model/outputs/bathymetry_reference_review_20260920_01'
SOURCE = ROOT / 'Review/3rd party Reference images'
DOC = ROOT / 'ChatGPT/CEAROI_BATHYMETRIC_DETAIL_PROPOSAL_2026-09-20.md'
prior = json.loads((OUT / 'bathymetry_reference_inventory_v1.json').read_text(encoding='utf-8'))
names = [item['filename'] for item in prior['reference_images']] + [
    'Bathymetry-and-main-currents-in-the-northern-Norwegian-Sea-Red-arrows-represent-the-420597630.png',
    'North-Atlantic-Bathymetry-Topography-map-Etopo2-NOOA-with-location-of-the-Grand-611351650.jpg',
    'The-general-bathymetry-of-the-North-East-Atlantic-Ocean-including-the-North-Sea-Seep-4230935988.png',
]

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

records = []
tiles = []
for index, name in enumerate(names, 1):
    path = SOURCE / name
    with Image.open(path) as im:
        im = ImageOps.exif_transpose(im).convert('RGB')
        width, height = im.size
        im.thumbnail((610, 448))
        tile = Image.new('RGB', (640, 540), '#f2efe9')
        tile.paste(im, ((640 - im.width) // 2, (460 - im.height) // 2))
        draw = ImageDraw.Draw(tile)
        for row, line in enumerate(textwrap.wrap(f'BREF-{index:02d}: {name}', width=89)):
            draw.text((12, 469 + row * 15), line, fill='black')
        draw.text((12, 520), f'Original: {width} x {height} px', fill='black')
        tiles.append(tile)
    records.append({'id': f'BREF-{index:02d}', 'filename': name,
                    'width': width, 'height': height, 'bytes': path.stat().st_size,
                    'sha256': sha(path)})
sheet = Image.new('RGB', (1280, math.ceil(len(tiles) / 2) * 540), '#f2efe9')
for index, tile in enumerate(tiles):
    sheet.paste(tile, ((index % 2) * 640, (index // 2) * 540))
with (OUT / 'bathymetry_reference_contact_sheet_v2.jpg').open('xb') as stream:
    sheet.save(stream, format='JPEG', quality=94)
inventory = {
    'created_utc': datetime.now(timezone.utc).isoformat(),
    'purpose': 'Eleven-image visual review, including three late additions; no DEM inversion',
    'supersedes_reference_list': 'bathymetry_reference_inventory_v1.json (preserved)',
    'reference_images': records,
    'project_source_evidence': 'source_snapshot and completion_source_snapshot_v2; source hashes in prior inventory and proposal_completion_v2.json',
}
with (OUT / 'bathymetry_reference_inventory_v2.json').open('x', encoding='utf-8') as stream:
    json.dump(inventory, stream, indent=2, ensure_ascii=False)

body = DOC.read_text(encoding='utf-8')
completion = json.loads((OUT / 'proposal_completion_v2.json').read_text(encoding='utf-8'))
expected_completion = completion['completion_source_sha256']
source_checks = []
for relative, expected in prior['project_source_sha256'].items():
    source_checks.append({'path': relative,
        'initial_snapshot_intact': sha(OUT / 'source_snapshot' / relative) == expected,
        'live_matches_reviewed_completion': sha(ROOT / relative) == expected_completion.get(relative, expected)})
completion_checks = [{'path': relative,
    'completion_snapshot_intact': sha(OUT / 'completion_source_snapshot_v2' / relative) == expected,
    'live_matches_reviewed_completion': sha(ROOT / relative) == expected}
    for relative, expected in expected_completion.items()]
target = OUT / 'proposal_completion_v3.json'
links = sorted(set(re.findall(r'\]\(<([^>]+)>\)', body)))
link_checks = [{'path': link, 'exists_or_is_this_report': Path(link).exists() or Path(link) == target} for link in links]
families = re.findall(r'^\| (B\d{2}) \|', body, re.MULTILINE)
image_rows = re.findall(r'^\| (BREF-\d{2}) ', body, re.MULTILINE)
reference_checks = [{'id': item['id'], 'unchanged': sha(SOURCE / item['filename']) == item['sha256'],
    'listed_dimensions_match': f"{item['width']}×{item['height']}" in body} for item in records]
current_files = sorted(path.name for path in SOURCE.iterdir() if path.is_file())
report = {
    'verified_utc': datetime.now(timezone.utc).isoformat(),
    'scope': 'Reference/documentation verification; no numerical marine-model validation',
    'document': str(DOC.relative_to(ROOT)), 'document_sha256': sha(DOC),
    'word_count_approximate': len(body.split()),
    'reviewed_bathymetric_reference_count': len(records),
    'reference_folder_file_count': len(current_files), 'reference_folder_files': current_files,
    'feature_catalogue_complete': families == [f'B{i:02d}' for i in range(1, 26)],
    'reference_table_complete': image_rows == [f'BREF-{i:02d}' for i in range(1, 12)],
    'reference_integrity': reference_checks, 'local_links': link_checks,
    'initial_source_integrity': source_checks, 'completion_source_integrity': completion_checks,
    'contact_sheet_dimensions': list(sheet.size),
    'retained_history': ['proposal_completion_v1.json', 'proposal_completion_v2.json'],
}
report['documentation_checks_pass'] = all([
    report['feature_catalogue_complete'], report['reference_table_complete'],
    all(item['unchanged'] and item['listed_dimensions_match'] for item in reference_checks),
    all(item['initial_snapshot_intact'] for item in source_checks),
    all(item['completion_snapshot_intact'] for item in completion_checks),
    all(item['exists_or_is_this_report'] for item in link_checks),
    '\ufffd' not in body,
])
report['live_source_changes_after_completion_snapshot'] = sorted(set(item['path'] for item in source_checks + completion_checks if not item['live_matches_reviewed_completion']))
with target.open('x', encoding='utf-8') as stream:
    json.dump(report, stream, indent=2, ensure_ascii=False)
print(json.dumps({key: report[key] for key in ['documentation_checks_pass', 'word_count_approximate',
    'reviewed_bathymetric_reference_count', 'reference_folder_file_count', 'feature_catalogue_complete',
    'reference_table_complete', 'live_source_changes_after_completion_snapshot', 'contact_sheet_dimensions']}, indent=2, ensure_ascii=False))
print(json.dumps({'added_reference_dimensions': [(item['filename'], item['width'], item['height']) for item in records[-3:]],
    'missing_links': [item['path'] for item in link_checks if not item['exists_or_is_this_report']]}, ensure_ascii=False))
if not report['documentation_checks_pass']:
    raise SystemExit(1)
