"""Final link, inventory and schema-integrity check for the reference catalogue."""
import hashlib
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'ChatGPT/physical_model/outputs/reference_classification_20260920_01'
DOC=ROOT/'ChatGPT/CEAROI_FEATURE_AND_DISTRICT_REFERENCE_CATALOGUE_2026-09-20.md'
def access(p): return Path('\\\\?\\'+str(p.absolute())) if os.name=='nt' else p
def sha(p): return hashlib.sha256(access(p).read_bytes()).hexdigest()
cat=json.loads((OUT/'feature_district_catalogue_v1.json').read_text(encoding='utf-8'))
inventory=json.loads((OUT/'reference_inventory_v2.json').read_text(encoding='utf-8'))
body=DOC.read_text(encoding='utf-8')
local_links=sorted(set(re.findall(r'\]\(<([^>]+)>\)',body)))
missing=[p for p in local_links if not access(Path(p)).exists()]
source=ROOT/'Review/3rd party Reference images'
extensions={'.jpg','.jpeg','.png','.avif','.webp','.tif','.tiff','.bmp'}
live=[]
for folder,dirs,files in os.walk(access(source)):
    for name in files:
        if Path(name).suffix.lower() in extensions:
            live.append((Path(folder)/name).relative_to(access(source)).as_posix())
reviewed={r['relative_path'] for r in cat['references']}
changed=[r['id'] for r in cat['references'] if sha(Path(r['absolute_path']))!=r['sha256']]
science_ids={s['id'] for s in cat['scientific_sources']}
science_links_valid=all(set(f['scientific_context_ids'])<=science_ids for f in cat['features'])
state_changes=[]
snapshot_integrity=[]
for relative,expected in inventory['project_source_sha256'].items():
    snapshot_integrity.append(sha(OUT/'source_snapshot'/relative)==expected)
    if sha(ROOT/relative)!=expected: state_changes.append(relative)
checks={
    'all_local_links_exist':not missing,
    'all_reviewed_images_unchanged':not changed,
    'source_snapshot_integrity':all(snapshot_integrity),
    'all_images_have_reference_entries':set(live)==reviewed,
    'reference_sections_complete':len(re.findall(r'^### REF-\d{3} —',body,re.M))==41,
    'district_sections_complete':len(re.findall(r'^### D\d{2} —',body,re.M))==36,
    'feature_table_complete':len(re.findall(r'^\| \*\*(?:L|B)\d{2} —',body,re.M))==63,
    'scientific_foreign_keys_valid':science_links_valid,
    'no_replacement_characters':'\ufffd' not in body and '\ufffd' not in json.dumps(cat,ensure_ascii=False),
}
report={'_meta':{'producer':Path(__file__).name,'verified_utc':datetime.now(timezone.utc).isoformat()},
    'checks':checks,'pass':all(checks.values()),'local_link_count':len(local_links),
    'reviewed_image_count':len(reviewed),'live_image_count':len(live),'missing_links':missing,
    'new_images_after_inventory':sorted(set(live)-reviewed),'missing_images_after_inventory':sorted(reviewed-set(live)),
    'changed_reference_ids':changed,'live_project_changes_since_snapshot':state_changes,
    'document_sha256':sha(DOC),'word_count_approximate':len(body.split()),
    'note':'Project source changes are reported for review cutoff awareness; this is a taxonomy, not an engine status audit.'}
with (OUT/'final_verification_v1.json').open('x',encoding='utf-8') as stream:
    json.dump(report,stream,indent=2,ensure_ascii=False)
print(json.dumps(report,indent=2,ensure_ascii=True))
if not report['pass']: raise SystemExit(1)
