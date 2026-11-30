"""Documentation-only exact union, preserving evidence for state upgrades."""
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

A = Path('C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/.claude/worktrees/obligations-registry/ChatGPT/physical_model/terrain-audit-2026-11-30')
SHARED = A / 'CEAROI_PHYS_LOG_code-coverage-map_v1.csv'
MAPS = [(A/'CEAROI_PHYS_LOG_recent-round-source-coverage_v1.json','CEAROI_PHYS_LOG_recent-round-source-evidence_v1.md')]
FULL = {'COMPLETE_BASELINE_AND_ALL_LINE_DIFF_READ', 'COMPLETE_EXECUTABLE_BODY_READ',
        'COMPLETE_LITERAL_BASELINE_AND_ALL_DELTAS_READ', 'COMPLETE_LITERAL_BODY_READ',
        'COMPLETE_SOURCE_BODY_OR_ALL_LITERAL_DELTAS_READ', 'COMPLETE_SOURCE_BODY_READ',
        'DIRECT_BODY_REVIEW', 'FULL_BASELINE_PLUS_COMPLETE_DELTA_READ',
        'FULL_LITERAL_BASELINE_AND_ALL_DELTAS_READ', 'FULL_LITERAL_SOURCE_BODY_READ',
        'OPERATION_BASELINE_AND_TRANSITIONS_READ', 'OPERATIVE_BASELINE_AND_REPLACEMENTS_READ'}
LIMITED = {'EXACT_TYPED_LITERAL_TEMPLATE_BODY_REVIEW', 'THIN_DISPATCH_BODY_REVIEW',
           'EXACT_THIN_DISPATCH_BODY_REVIEW'}


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def counts(rows):
    states = dict(sorted(Counter(r['semantic_review'] for r in rows).items()))
    return dict(unique_hashes=len({r['sha256'] for r in rows}),
                full_body_or_complete_transitions=sum(n for s, n in states.items() if s in FULL),
                limited_templates_or_dispatch=sum(n for s, n in states.items() if s in LIMITED),
                states=states)


def main(a):
    assert declared.record()['declaration']['no_world_region']
    shared_before = digest(SHARED)
    assert shared_before == '52b8b38167462f8c1535456318b9415f7f03240e7125e9cf75770cb182800b52'
    with SHARED.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        fields = reader.fieldnames
        rows = list(reader)
    assert len(rows) == len({r['sha256'] for r in rows})
    before = counts(rows)
    known = {r['sha256']: r for r in rows}
    merges = []
    promotions = []
    evidence_extensions = []
    for map_path, evidence in MAPS:
        assert digest(map_path) == '198b2af762050c0a3f28c30de792c52d54beefdf181ed725491f2cca650aeaad'
        doc = json.loads(map_path.read_text(encoding='utf-8-sig'))
        records = doc if isinstance(doc, list) else doc.get('records', doc.get('identities'))
        added = prior = upgraded = 0
        for r in records:
            state = r.get('semantic_review', r.get('review_state', r.get('state')))
            assert state in FULL, (r['path'], state)
            p = Path(r['path'])
            sha = digest(p)
            assert sha == r['sha256'], str(p)
            basis = evidence + '; exact full source body or complete literal baseline/all transitions; no execution inference'
            if sha in known:
                row = known[sha]
                if row['semantic_review'] not in FULL:
                    old = dict(row)
                    row['semantic_review'] = state
                    row['coverage_basis'] = basis + '; prior bounded proof retained: ' + old['coverage_basis']
                    promotions.append(dict(sha256=sha, previous=old, body_evidence_map=str(map_path),
                                           incoming_path=str(p), new_state=state))
                    upgraded += 1
                else:
                    prior += 1
                    if evidence not in row['coverage_basis']:
                        old_basis = row['coverage_basis']
                        row['coverage_basis'] += '; additional independent team source reading: ' + basis
                        evidence_extensions.append(dict(sha256=sha, previous_basis=old_basis, additional_map=str(map_path), additional_evidence=evidence))
                continue
            row = {k: '' for k in fields}
            row.update(family=r.get('family', re.sub(r'_v\d+$', '', p.stem)),
                       path=str(p).replace('\\', '/'), sha256=sha, semantic_review=state,
                       coverage_basis=basis,
                       execution_identity_status='NOT_INFERRED_FROM_SOURCE_USE_EXACT_RECEIPT')
            rows.append(row)
            known[sha] = row
            added += 1
        merges.append(dict(map=str(map_path), map_sha256=digest(map_path), paths=len(records),
                           unique_hashes=len({r['sha256'] for r in records}), fresh_rehash_matches=len(records),
                           added_hashes=added, existing_full_body=prior, scoped_state_upgrades=upgraded,
                           evidence=evidence))
    fe = Path('F:/LP-terrain/ChatGPT/world_model/evidence')
    pending269 = json.loads((fe/'au121/code_r54/out/CEAROI_PHYS_LOG_scratch-process-remainder-scope_v1.json').read_text(encoding='utf-8-sig'))
    pending_records = pending269.get('pending', pending269.get('identities', pending269.get('records')))
    assert pending_records is not None
    intersection = sorted({r['sha256'] for r in records}&{r['sha256'] for r in pending_records})
    s12 = json.loads((fe / 'au120/patcherext_r1/out/CEAROI_PHYS_LOG_s12-patcher-extension-scope_v1.json').read_text(encoding='utf-8-sig'))
    direct = json.loads((fe / 'au120/directsource_r1/out/CEAROI_PHYS_LOG_direct-v3-source-scope_v1.json').read_text(encoding='utf-8-sig'))
    s10 = json.loads((fe / 'au121/code_r30/out/CEAROI_PHYS_LOG_s10-source-scope_v1.json').read_text(encoding='utf-8-sig'))
    now_full = {r['sha256'] for r in rows if r['semantic_review'] in FULL}
    reconciliation = {}
    for name, cohort, expected in [('s12_assigned', s12['pending'], 417), ('direct_assigned', direct['pending'], 212), ('s10_all_aliases', s10['all_selected'], 93)]:
        hashes = {r['sha256'] for r in cohort}
        assert len(hashes) == expected and hashes <= now_full, name
        reconciliation[name] = dict(exact_hashes=len(hashes), complete_body_hashes=len(hashes & now_full), semantic_debt_in_frozen_cohort=0)
    assert digest(SHARED) == shared_before
    dest = a.out / SHARED.name
    with dest.open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(sorted(rows, key=lambda r: (r['path'], r['sha256'])))
    proof = dict(before=before, after=counts(rows), shared_before_sha256=shared_before,
                 shared_after_sha256=digest(dest), merges=merges, state_upgrades=promotions, evidence_extensions=evidence_extensions,
                 frozen_cohort_reconciliation=reconciliation, incoming_intersection_frozen269=intersection, source_only=True, targets_imported=0, targets_executed=0, world_cells_read=0)
    (a.out / 'CEAROI_PHYS_LOG_source-coverage-union_r79.json').write_text(
        json.dumps(proof, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(before=before['unique_hashes'], after=proof['after']['unique_hashes'],
                          full_body=proof['after']['full_body_or_complete_transitions'],
                          limited=proof['after']['limited_templates_or_dispatch'],
                          state_upgrades=len(promotions), merges=merges,
                          shared_after_sha256=proof['shared_after_sha256'])))


if __name__ == '__main__':
    dispatch(main)
