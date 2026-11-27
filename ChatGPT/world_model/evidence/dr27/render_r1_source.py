"""Rebuild the draft editor from the signed block-review export. No terrain is regenerated."""
import argparse
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / 'ui27/render_r1/out/LP_BLOCK_REVIEW.html'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def build(out):
    data = ORIGINAL.read_bytes()
    signed = json.loads(ORIGINAL.with_name('ARTIFACT.json').read_bytes())
    if digest(data) != signed['artifact']['sha256']:
        raise ValueError('Original block-review export changed')
    old = data.decode('utf-8')
    block_data = re.search(r'<script id="blockData" type="application/json">(.*?)</script>', old, re.S)[1]
    plate = re.search(r'<image id="plate"[^>]*href="([^"]+)"', old)[1]
    template = (HERE / 'review_template.html').read_text(encoding='utf-8')
    inserts = {'__DRAFT_LOGIC__': (HERE / 'editor.js').read_text(encoding='utf-8'),
               '__TERRAIN_ADVICE__': (HERE / 'suggestions.js').read_text(encoding='utf-8'),
               '__BLOCK_RECORDS__': block_data, '__EXISTING_PLATE__': plate}
    for key, contents in inserts.items():
        if template.count(key) != 1:
            raise ValueError(key)
        template = template.replace(key, contents)
    out.mkdir(parents=True, exist_ok=True)
    page = out / 'LP_BLOCK_REVIEW.html'
    page.write_text(template, encoding='utf-8', newline='\n')
    report = {'old_artifact_sha256': digest(data), 'block_data_sha256': digest(block_data.encode()),
              'blocks': len(json.loads(block_data)['blocks']), 'new_artifact_sha256':digest(page.read_bytes())}
    assert report['blocks'] == 225
    (out / 'ARTIFACT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,required=True)
    args, _ = parser.parse_known_args()
    build(args.out)
