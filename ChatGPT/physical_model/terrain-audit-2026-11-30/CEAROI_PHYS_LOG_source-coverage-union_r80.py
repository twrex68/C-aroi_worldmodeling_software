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
MAPS = [(A/'CEAROI_PHYS_LOG_opaque-next-source-coverage_v1.json','CEAROI_PHYS_LOG_opaque-next-source-evidence_v1.md'), (A/'CEAROI_PHYS_LOG_obligations-source-coverage_v1.json','CEAROI_PHYS_LOG_obligations-source-evidence_v1.md')]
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
    assert shared_before == '7563e54c838e97c166ae1328d56e343375b4af0e3800c888cfa25e011ce40ba5'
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
        expected = {'CEAROI_PHYS_LOG_opaque-next-source-coverage_v1.json':'852565fc9dce574ab20a363465accb8fdb48e336f0593698dd530a22f88b56be','CEAROI_PHYS_LOG_obligations-source-coverage_v1.json':'9bffad02baefb80b93292d23e3ac9b65f5fc2201bfde2f3b89208ac9a437a304'}
        assert digest(map_path) == expected[map_path.name]
        doc = json.loads(map_path.read_text(encoding='utf-8-sig'))
        records = doc if isinstance(doc, list) else doc.get('records', doc.get('identities'))
        if 'obligations-source' in map_path.name:
            prior_rows=[r for r in records if r['semantic_review']=='PRIOR_COMPLETE_BODY_EXACT_HASH']
            unavailable=[r for r in records if r['semantic_review']=='UNAVAILABLE_FROZEN_IDENTITY_NOT_READ']
            assert len(prior_rows)==18 and all(r['sha256'] in known for r in prior_rows)
            assert len(unavailable)==1 and unavailable[0]['sha256']=='bfd892cd27216a3a9960fdd960524c6c200ee527700da01d71d02ec86c0015ca'
            assert unavailable[0]['sha256'] not in known
            records=[r for r in records if r['semantic_review']=='COMPLETE_LITERAL_BODY_READ']
            assert len(records)==1 and records[0]['sha256']=='c679b3f715bc4dd4f641174872e844dcc5a388c41f1dbb72ba9873a9f350fc62'
            capture=Path(doc['capture']);assert digest(capture)==doc['capture_sha256']
            owner=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/obligationsclose_r1_owner.result.json')
        else:
            assert len(records)==30 and digest(A/evidence)==doc['evidence_sha256']
            owner=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/opaqueclose_r2_owner.result.json')
        receipt=json.loads(owner.read_text(encoding='utf-8-sig'))
        assert receipt['exit_code']==0 and receipt['accounting']['active_processes']==0
        added = prior = upgraded = 0
        for r in records:
            state = r.get('semantic_review', r.get('review_state', r.get('state')))
            assert state in FULL, state
            p = Path(r.get('path') or r['fresh_alias_checks'][0]['path'])
            sha = digest(p)
            assert sha == r['sha256'] and p.stat().st_size==r['bytes'], str(p)
            raw=Path(r.get('retained_original') or r['evidence_basis'][0]['source_capture_path'])
            assert digest(raw)==sha and raw.stat().st_size==r['bytes']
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
                           evidence=evidence, closure_receipt=str(owner),closure_receipt_sha256=digest(owner),fresh_raw_matches=len(records)))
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
    (a.out / 'CEAROI_PHYS_LOG_source-coverage-union_r80.json').write_text(
        json.dumps(proof, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(before=before['unique_hashes'], after=proof['after']['unique_hashes'],
                          full_body=proof['after']['full_body_or_complete_transitions'],
                          limited=proof['after']['limited_templates_or_dispatch'],
                          state_upgrades=len(promotions), merges=merges,
                          shared_after_sha256=proof['shared_after_sha256'])))


if __name__ == '__main__':
    dispatch(main)
