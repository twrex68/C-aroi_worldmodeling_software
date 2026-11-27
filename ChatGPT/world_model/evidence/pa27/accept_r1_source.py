"""Freeze the wording and earlier, separately saved drafts of the accepted individual proposals."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
import subprocess

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE.parent
MODEL = EVIDENCE.parent
PAGE = EVIDENCE/'dr27/render_r1/out/LP_BLOCK_REVIEW.html'
ADVICE = EVIDENCE/'dr27/suggestions.js'
SOURCE = EVIDENCE/'bi27/blocks_r2/out/BLOCK_REVIEW.json'
MASK = SOURCE.with_name('BLOCK_MASKS.npz')
WORDS = 'all proposals accepted on review.'


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def main(out):
    inputs = [(PAGE,'8317aeaa7b24051d6a685aeb0b0a83f5b696c1b5be79e84c6f2d561126fa6350'),
              (ADVICE,'b077a06a86b44decd8ebd8a156ea89a7c73df5103d59e08bbd857bdad25ffc73'),
              (SOURCE,'f652536700b9136df141fb60881fbb7bb289f3039db7cd22b5bc00774df67408'),
              (MASK,'5d100ef4698c47b74c7ab53045b2bf23bdf2ca1286c11a1985fbe09b22b5762d')]
    for path,expected in inputs:
        if digest(path) != expected:
            raise ValueError('Review source changed: ' + str(path))
    signed = json.loads(SOURCE.read_bytes())
    assert signed['mask_sha256'] == digest(MASK)
    html = PAGE.read_text(encoding='utf-8')
    published = json.loads(re.search(r'<script id="blockData" type="application/json">(.*?)</script>',html,re.S)[1])['blocks']
    by_id = {row['id']:row for row in published}
    run = subprocess.run([shutil.which('node'),str(HERE/'proposals.cjs'),str(PAGE),str(ADVICE)],
                         check=True,stdout=subprocess.PIPE,timeout=60)
    proposals = {r['id']:r for r in json.loads(run.stdout)}
    prior_file = HERE/'PRIOR_DRAFTS.json'
    drafts = json.loads(prior_file.read_bytes())['entries']
    assert set(drafts) <= set(by_id)
    assert set(by_id) == set(proposals) == {r['id'] for r in signed['blocks']} and len(by_id) == 225
    blocks = []
    scope = Counter()
    for row in signed['blocks']:
        key = row['id']
        assert all(by_id[key][k] == v for k,v in row.items())
        prior = drafts.get(key)
        old = row['proposal']
        accepted = proposals[key]['suggestion']
        if prior and (prior['choice'] != 'proposed' or prior['note'] or prior['text'] not in (old,accepted)):
            raise ValueError('Specific author wording needs reconciliation for ' + key)
        role = ('governed' if row['ordinary_cells'] == 0 else 'mixed' if row['excluded_plain_cells'] else 'ordinary')
        scope[role] += 1
        r = {k:row[k] for k in ('id','district','row','col','centre_latlon','bbox_yx','dry_plain_cells','ordinary_cells',
                                'excluded_plain_cells','exclusions','neighbours','proposal')}
        r.update(accepted_text=accepted, prior_draft=prior, geographic_evidence=proposals[key]['evidence'],
                 treatment=role,decision_status='accepted',authority='D-115')
        blocks.append(r)
    assert dict(scope) == {'governed':21,'mixed':37,'ordinary':167}
    output = dict(schema='lp-individual-block-acceptance-v1',user_words=WORDS,decision='D-115',
                  scope='The 225 individual LP level-plain proposals shown in the project reviewer.',
                  source_sha256={str(p.relative_to(MODEL).as_posix()):v for p,v in inputs},
                  prior_drafts_sha256=digest(prior_file),source_mask_sha256=digest(MASK),
                  summary=dict(accepted=len(blocks),districts=len({r['district'] for r in blocks}),prior_drafts=len(drafts),
                               blocks_by_treatment=dict(scope),ordinary_cells=sum(r['ordinary_cells'] for r in blocks),
                               excluded_plain_cells=sum(r['excluded_plain_cells'] for r in blocks)),blocks=blocks)
    out.mkdir(parents=True,exist_ok=True)
    (out/'ACCEPTED.json').write_text(json.dumps(output,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,required=True)
    args,_ = parser.parse_known_args()
    main(args.out)
