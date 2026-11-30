"""Consolidate two metadata inventories without reopening any dataset."""
import collections
import csv
import json
from pathlib import Path

from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

BASE = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120')
JOBS = ('inventory_r2', 'inventory_r3')


def main(a):
    assert declared.record()['declaration']['no_world_region']
    owners = {job: load_json(BASE/(job+'_owner.result.json')) for job in JOBS}
    assert owners['inventory_r2']['state'] == 'TIME_LIMIT'
    assert owners['inventory_r3']['state'] == 'WORKER_EXITED' and owners['inventory_r3']['exit_code'] == 0
    assert all(v['accounting']['active_processes'] == 0 for v in owners.values())
    tail = load_json(BASE/'inventory_r3/out/CEAROI_PHYS_LOG_inventory-summary_v1.json')
    assert tail['prior_inventory_jobs'] == ['inventory_r2']
    defects, duplicates, files, facts, headers = [], collections.Counter(), {}, {}, {}
    source_metadata = {}
    required = ('root', 'path', 'bytes', 'modified_utc', 'kind', 'sha256', 'terrain_hint')
    for job in JOBS:
        folder = BASE/job/'out'
        source_metadata[job] = dict(owner=owners[job], owner_identity=file_identity(BASE/(job+'_owner.result.json')),
            source_identity=file_identity(BASE/(job+'_source.py')), inputs={})
        for name in ('file-inventory', 'code-inventory', 'data-headers'):
            suffix = '.csv' if name == 'file-inventory' else '.jsonl'
            path = folder/('CEAROI_PHYS_LOG_'+name+'_v1'+suffix)
            source_metadata[job]['inputs'][name] = dict(path=str(path), **file_identity(path))
            with path.open(encoding='utf-8', newline='') as stream:
                if name == 'file-inventory':
                    for lineno, row in enumerate(csv.DictReader(stream), 2):
                        if not all(row.get(k) is not None for k in required) or None in row:
                            defects.append(dict(job=job, file=name, line=lineno, issue='incomplete_csv_row', row=row))
                            continue
                        try:
                            int(row['bytes'])
                        except ValueError:
                            defects.append(dict(job=job, file=name, line=lineno, issue='invalid_csv_size', row=row))
                            continue
                        ident = (row['root'], row['path'])
                        if ident in files:
                            duplicates[name] += 1
                            if files[ident] != row:
                                defects.append(dict(job=job, file=name, issue='changed_metadata_during_traversal', key=ident,
                                                    before=files[ident], after=row))
                        files[ident] = row
                else:
                    for lineno, line in enumerate(stream, 1):
                        try:
                            row = json.loads(line)
                        except (ValueError, TypeError) as exc:
                            defects.append(dict(job=job, file=name, line=lineno, issue='invalid_jsonl', error=str(exc)))
                            continue
                        if name == 'code-inventory':
                            ident = row['sha256']
                            if ident in facts:
                                duplicates[name] += 1
                                if facts[ident]['facts'] != row['facts']:
                                    defects.append(dict(job=job, file=name, issue='same_sha_different_facts', sha256=ident))
                            else:
                                facts[ident] = row
                        else:
                            ident = (row['root'], row['path'])
                            if ident in headers:
                                duplicates[name] += 1
                                if headers[ident] != row:
                                    defects.append(dict(job=job, file=name, issue='different_header_for_exact_path', key=ident))
                            headers[ident] = row
    counts = collections.Counter()
    groups = collections.defaultdict(list)
    for ident, row in files.items():
        counts[row['kind']] += 1
        counts['bytes'] += int(row['bytes'])
        if row['kind'] == 'code':
            groups[row['sha256']].append(row['root']+':'+row['path'])
    dataset_keys = {ident for ident,row in files.items() if row['kind'] == 'dataset'}
    missing_headers = sorted(dataset_keys-headers.keys())
    orphan_headers = sorted(headers.keys()-dataset_keys)
    missing_facts = sorted(groups.keys()-facts.keys())
    # A killed worker may have emitted a header/fact before its CSV row. r3 should recover it.
    assert not missing_headers and not missing_facts, (missing_headers, missing_facts)
    paths = {name:a.out/('CEAROI_PHYS_LOG_'+name+'_v1.'+ext) for name,ext in
             [('file-inventory','csv'),('code-inventory','jsonl'),('data-headers','jsonl')]}
    with paths['file-inventory'].open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(required)); writer.writeheader(); writer.writerows(files.values())
    with paths['code-inventory'].open('w', encoding='utf-8') as stream:
        for digest in groups:
            stream.write(json.dumps(facts[digest], ensure_ascii=False)+'\n')
    with paths['data-headers'].open('w', encoding='utf-8') as stream:
        for ident in dataset_keys:
            stream.write(json.dumps(headers[ident], ensure_ascii=False)+'\n')
    group_path = a.out/'CEAROI_PHYS_LOG_source-groups_v1.csv'
    with group_path.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.writer(stream); writer.writerow(['sha256','copies','representative','all_locations'])
        for digest, locations in groups.items():
            writer.writerow([digest,len(locations),locations[0],json.dumps(locations,ensure_ascii=False)])
    header_errors = [dict(root=h['root'],path=h['path'],header=h['header']) for k,h in headers.items()
                     if k in dataset_keys and h['header'].get('header_status') == 'ERROR']
    provenance = a.out/'CEAROI_PHYS_LOG_consolidation-provenance_v1.json'
    provenance.write_text(json.dumps(dict(source_jobs=source_metadata, duplicate_counts=dict(duplicates),
        defects=defects, orphan_headers=orphan_headers, missing_headers=missing_headers, missing_code_facts=missing_facts,
        source_header_errors=header_errors, cells_decoded=0), ensure_ascii=False, indent=2)+'\n',encoding='utf-8')
    summary = dict(roots=tail['roots'],active_worktree=str(a.root),counts=dict(counts),
        unique_code_identities=len(groups),files={k:dict(path=str(p),**file_identity(p)) for k,p in paths.items()},
        source_groups=dict(path=str(group_path),**file_identity(group_path)),
        provenance=dict(path=str(provenance),**file_identity(provenance)),
        prior_inventory_jobs=list(JOBS), previously_recorded_paths_skipped=tail['previously_recorded_paths_skipped'],
        errors=tail['errors'],exclusions=tail['exclusions'],header_error_count=len(header_errors),
        consolidation_defect_count=len(defects),cells_decoded=0,
        enumeration_complete_subject_to_errors_and_exclusions=True,
        completeness='The resumed traversal completed. Exact-path records consolidated. Known errors and exclusions retained. This is not semantic review, effective-resolution qualification, v2 reconciliation, or transitive lineage completion.',
        lost_partial_job_error_list='r2 did not persist a final traversal error list before TIME_LIMIT; r3 retraversed roots and records current errors, but transient r2-only exceptions cannot be recovered.')
    summary_path=a.out/'CEAROI_PHYS_LOG_inventory-summary_v1.json'
    summary_path.write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    pointer=dict(directory=str(a.out),complete=True,scope=summary['completeness'],
        summary_identity=file_identity(summary_path),source_jobs=list(JOBS),cells_decoded=0)
    (BASE/'INVENTORY_CURRENT.json').write_text(json.dumps(pointer,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(counts=dict(counts),unique_code_identities=len(groups),header_errors=len(header_errors),
                         traversal_errors=len(tail['errors']),exclusions=len(tail['exclusions']),defects=len(defects))),flush=True)


if __name__ == '__main__':
    dispatch(main)
