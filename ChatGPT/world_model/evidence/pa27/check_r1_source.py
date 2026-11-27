"""Check the accepted record against the individual map payload and both proposal generations."""
import argparse
from collections import Counter
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


class BlockData(HTMLParser):
    def __init__(self):
        super().__init__()
        self.active = False
        self.payload = ''

    def handle_starttag(self, tag, attrs):
        if tag == 'script':
            self.active = dict(attrs).get('id') == 'blockData'

    def handle_endtag(self, tag):
        if tag == 'script':
            self.active = False

    def handle_data(self, data):
        if self.active:
            self.payload += data


def run(out):
    source = HERE/'accept_r1/out/ACCEPTED.json'
    manifest = json.loads(source.read_bytes())
    html = BlockData()
    html.feed((HERE.parent/'dr27/render_r1/out/LP_BLOCK_REVIEW.html').read_text(encoding='utf-8'))
    inventory = {r['id']:r for r in json.loads(html.payload)['blocks']}
    accepted = {r['id']:r for r in manifest['blocks']}
    drafts = json.loads((HERE/'PRIOR_DRAFTS.json').read_bytes())['entries']
    assert len(accepted) == len(manifest['blocks']) == 225 and set(accepted) == set(inventory)
    assert manifest['user_words'] == 'all proposals accepted on review.'
    assert set(drafts) == {k for k,r in accepted.items() if r['prior_draft'] is not None}
    for key,row in accepted.items():
        original = inventory[key]
        assert row['decision_status']=='accepted' and row['authority']=='D-115'
        assert all(row[k] == original[k] for k in ('bbox_yx','district','row','col','ordinary_cells',
                   'excluded_plain_cells','dry_plain_cells','exclusions','neighbours','proposal','centre_latlon'))
        if key in drafts:
            assert row['prior_draft'] == drafts[key] and not drafts[key]['note']
            assert drafts[key]['text'] in [original['proposal'],row['accepted_text']]
        assert row['ordinary_cells'] + row['excluded_plain_cells'] == row['dry_plain_cells']
        assert sum(row['exclusions'].values()) == row['excluded_plain_cells']
    counts = Counter(r['district'] for r in accepted.values())
    result = dict(status='PASS',accepted=len(accepted),districts=len(counts),prior_saved=len(drafts),
                  unresolved=0,governed=sum(not r['ordinary_cells'] for r in accepted.values()),
                  cells_eligible=sum(r['ordinary_cells'] for r in accepted.values()),
                  cells_reserved=sum(r['excluded_plain_cells'] for r in accepted.values()),
                  accepted_sha256=sha256(source.read_bytes()).hexdigest())
    assert result['districts']==16 and result['governed']==21 and result['cells_eligible']==1559200 and result['cells_reserved']==232260
    out.mkdir(parents=True,exist_ok=True)
    lines = ['# Accepted LP plain treatments by district','',
             'D-115, 27 November 2026. The author accepted all 225 proposals. Cells set aside already carry other terrain or water controls.','']
    for district,n in sorted(counts.items()):
        lines.extend([f'## {district} ({n} blocks)','','| Block | Eligible cells | Cells set aside | Accepted treatment |',
                      '|---|---:|---:|---|'])
        for r in sorted((r for r in accepted.values() if r['district']==district),key=lambda r:(r['row'],r['col'])):
            lines.append(f"| {r['id']} | {r['ordinary_cells']:,} | {r['excluded_plain_cells']:,} | {r['accepted_text']} |")
        lines.append('')
    (out/'TREATMENTS.md').write_text('\n'.join(lines),encoding='utf-8')
    (out/'CHECK.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,required=True)
    args,_=parser.parse_known_args()
    run(args.out)
