"""Metadata-only family correction: unversioned baselines share revision families."""
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

SCOPE = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au121/code_r33/out/CEAROI_PHYS_LOG_scratch-source-scope_v1.json')


def main(a):
    assert declared.record()['declaration']['no_world_region']
    doc = json.loads(SCOPE.read_text(encoding='utf-8-sig'))
    assert hashlib.sha256(SCOPE.read_bytes()).hexdigest() == 'b76fda84cc42826c1b4bc8dd540b60b2c3b06dce5f97159e47a171bff3cbcb06'
    groups = defaultdict(list)
    for record in doc['pending']:
        name = record['normalized_matching_aliases'][0].split('/_scratch/', 1)[1]
        key = re.sub(r'[_-][vr]\d+(?=[_.-]|$)', '', name)
        groups[key].append(record)
    batches = []
    current = []
    current_bytes = 0
    for key in sorted(groups):
        members = groups[key]
        byte_count = sum(r['bytes'] for r in members)
        if current and (len(current) + len(members) > 150 or current_bytes + byte_count > 950000):
            batches.append(current)
            current = []
            current_bytes = 0
        current += members
        current_bytes += byte_count
    if current:
        batches.append(current)
    before = {r['sha256'] for r in doc['first_batch']}
    after = {r['sha256'] for r in batches[0]}
    result = dict(scope_path=str(SCOPE), scope_sha256=hashlib.sha256(SCOPE.read_bytes()).hexdigest(),
                  prior_family_count=doc['counts']['pending_families'], revised_family_count=len(groups),
                  prior_batch000_hashes=sorted(before), corrected_batch000_hashes=sorted(after),
                  batch000_identity_set_unchanged=before == after,
                  first_batch_family_count=len({re.sub(r'[_-][vr]\d+(?=[_.-]|$)', '', r['normalized_matching_aliases'][0].split('/_scratch/', 1)[1]) for r in batches[0]}),
                  reason='Explicit revision/version tokens are removed rather than replaced by a VN token, so an unversioned baseline and its r2/v2 variants share a family.',
                  corrected_families=[dict(family=k, hashes=[r['sha256'] for r in groups[k]]) for k in sorted(groups)],
                  corrected_batches=[dict(index=i, identities=len(b), source_bytes=sum(r['bytes'] for r in b), hashes=[r['sha256'] for r in b]) for i, b in enumerate(batches)],
                  source_only=True, source_payloads_read=0, targets_executed=0, world_cells_read=0)
    p = a.out / 'CEAROI_PHYS_LOG_scratch-family-reconciliation_v1.json'
    p.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: result[k] for k in ('prior_family_count', 'revised_family_count', 'batch000_identity_set_unchanged', 'first_batch_family_count')}))


if __name__ == '__main__':
    dispatch(main)
