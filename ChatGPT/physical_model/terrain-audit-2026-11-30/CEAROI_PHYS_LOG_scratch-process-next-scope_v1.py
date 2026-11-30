"""Freeze only a disjoint parent-authorized 150-200 scratch-source cohort."""
import csv
import hashlib
import json
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

HERE = Path(__file__).parent
SCOPE = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au121/code_r33/out/CEAROI_PHYS_LOG_scratch-source-scope_v1.json')
ACTIVE = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/scratchscope_r1/out/CEAROI_PHYS_LOG_scratch-next-source-scope_v1.json')


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def main(a):
    assert declared.record()['declaration']['no_world_region']
    assert sha(SCOPE.read_bytes()) == 'b76fda84cc42826c1b4bc8dd540b60b2c3b06dce5f97159e47a171bff3cbcb06'
    assert sha(ACTIVE.read_bytes()) == 'b7e280680bb03c7d57e1e7b2cf68d0f14189a5f38d2150a2b3f32e946f15de97'
    frozen = json.loads(SCOPE.read_text(encoding='utf-8'))
    active = json.loads(ACTIVE.read_text(encoding='utf-8'))
    other_path=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/cscratchscope_r1/out/CEAROI_PHYS_LOG_scratch-conversation-next-scope_v1.json')
    assert sha(other_path.read_bytes())=='aec093e449243a72d3863990f9f6c1124fcf4d68a3a12caf2a85bea6366ad07d'
    other=json.loads(other_path.read_text(encoding='utf-8'))
    other_hashes={r['sha256'] for r in other['records']}
    assert len(other_hashes)==161
    active_hashes = {r['sha256'] for r in active['records']}
    assert len(active_hashes) == 160
    family_path = HERE / 'CEAROI_PHYS_LOG_scratch-family-reconciliation_v1.json'
    assert sha(family_path.read_bytes()) == '2ab5944eb9c9544ed16985141043cfde9caf95bc15bafc576434599eb4df2f2e'
    reconciliation = json.loads(family_path.read_text(encoding='utf-8'))
    states_path = HERE / 'CEAROI_PHYS_LOG_source-review-states_v1.json'
    states = set(json.loads(states_path.read_text(encoding='utf-8'))['full_body_aliases'])
    shared = HERE / 'CEAROI_PHYS_LOG_code-coverage-map_v1.csv'
    with shared.open(encoding='utf-8-sig', newline='') as stream:
        shared_rows = list(csv.DictReader(stream))
    assert sha(shared.read_bytes())=='66e477780570ceeb4d24e95af544b94dbe2c80e8f59d038f77fc64fb600d45c0'
    states |= {'EXACT_TYPED_LITERAL_TEMPLATE_BODY_REVIEW','THIN_DISPATCH_BODY_REVIEW','EXACT_THIN_DISPATCH_BODY_REVIEW'}
    complete = {r['sha256'].lower() for r in shared_rows if r['semantic_review'] in states}
    maps = []

    def walk(value):
        if isinstance(value, list):
            for member in value:
                walk(member)
        elif isinstance(value, dict):
            digest = value.get('sha256')
            if isinstance(digest, str) and any(value.get(key) in states for key in
                    ('semantic_review', 'source_review', 'state', 'semantic_review_state', 'review_state', 'reading_state')):
                complete.add(digest.lower())
            for member in value.values():
                if isinstance(member, (list, dict)):
                    walk(member)

    paths = set(HERE.glob('CEAROI_PHYS_LOG_*coverage*.json')) | set(HERE.glob('CEAROI_PHYS_LOG_*reviewed-identities*.json'))
    for path in sorted(paths):
        blob = path.read_bytes()
        walk(json.loads(blob))
        maps.append(dict(path=str(path), sha256=sha(blob)))
    prior = {h for batch in reconciliation['corrected_batches'] if batch['index'] <= 2 for h in batch['hashes']}
    assert len(prior) == 343
    forbidden = complete | prior | active_hashes | other_hashes
    pending = {row['sha256']: row for row in frozen['pending']}
    chosen, families = [], []
    for family in sorted(reconciliation['corrected_families'], key=lambda row: row['family']):
        hashes = [h for h in family['hashes'] if h not in forbidden]
        if not hashes:
            continue
        if chosen and len(chosen) + len(hashes) > 200:
            break
        chosen.extend(hashes)
        families.append(dict(family=family['family'], hashes=hashes,
                             already_closed_hashes=[h for h in family['hashes'] if h in complete]))
        if len(chosen) >= 160:
            break
    assert 150 <= len(chosen) <= 200 and not set(chosen) & forbidden
    for family in families:
        original = next(f for f in reconciliation['corrected_families'] if f['family'] == family['family'])
        assert not set(original['hashes']) & (active_hashes|other_hashes)
        assert set(family['hashes']) | set(family['already_closed_hashes']) == set(original['hashes'])
    rows = [pending[h] for h in chosen]
    result = dict(scope='PARENT_AUTHORIZED_DISJOINT_NEXT_SCRATCH_PROCESS_COHORT',
                  exact_count=len(rows), source_bytes=sum(r['bytes'] for r in rows),
                  family_count=len(families), families=families, records=rows,
                  frozen_scope_path=str(SCOPE), frozen_scope_sha256=sha(SCOPE.read_bytes()),
                  family_map_path=str(family_path), family_map_sha256=sha(family_path.read_bytes()),
                  active_lineage_scope_path=str(ACTIVE), active_lineage_scope_sha256=sha(ACTIVE.read_bytes()),
                  active_lineage_hashes=sorted(active_hashes), active_conversation_path=str(other_path),active_conversation_sha256=sha(other_path.read_bytes()),active_conversation_hashes=sorted(other_hashes),excluded_prior_hashes=sorted(prior),
                  shared_csv_path=str(shared), shared_csv_sha256=sha(shared.read_bytes()),
                  shared_rows=len(shared_rows), complete_identity_count=len(complete), review_maps=maps,
                  semantic_state='FROZEN_NOT_CAPTURED_OR_BODY_READ',
                  targets_imported=False, targets_executed=False, world_arrays_read=False)
    out = a.out / 'CEAROI_PHYS_LOG_scratch-process-next-scope_v1.json'
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(dict(count=len(rows), source_bytes=result['source_bytes'], families=len(families),
                          first_family=families[0]['family'], last_family=families[-1]['family'],
                          sha256=sha(out.read_bytes()))), flush=True)


if __name__ == '__main__':
    dispatch(main)
