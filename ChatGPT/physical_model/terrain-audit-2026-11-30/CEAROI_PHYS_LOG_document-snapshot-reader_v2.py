"""Lossless documentary snapshot decomposition; no semantic or terrain execution."""
import collections
import csv
import hashlib
import json
import time
from pathlib import Path

from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch


CATALOG = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/notes_r1/out/CEAROI_PHYS_LOG_notes-catalog_v1.csv')
CATALOG_SHA = '475a78e3bd81ad0bf6e196f5aad59a4ca7c035b195089f29e7bbff0cf80e618c'
ROOTS = {'PROJECT': Path('C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding'),
         'FSTORE': Path('F:/LP-terrain')}
FAMILIES = ('WIKI_REVIEW_RULINGS.md', 'LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md',
            'AUTHOR_DECISION_QUEUE.md', 'CEAROI_CURRENT_STATE_MANIFEST.md',
            'LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md',
            'LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md', 'HANDOFF_CARRAND_PILOT.md')


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def emit(stream, value):
    stream.write(json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(',', ':')) + '\n')


def main(a):
    assert declared.record()['declaration']['no_world_region']
    started = time.perf_counter()
    assert digest(CATALOG.read_bytes()) == CATALOG_SHA
    selected = {name: collections.defaultdict(list) for name in FAMILIES}
    with CATALOG.open(encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            if not row['sha256']:
                continue
            name = Path(row['path']).name
            family = next((x for x in FAMILIES if name.endswith(x)), None)
            if family:
                selected[family][row['sha256']].append(row)
    assert len(selected['WIKI_REVIEW_RULINGS.md']) == 580
    unique = {}
    payload = bytearray()
    errors, summaries = [], []
    catalog_size_mismatches = []
    total_inputs = total_source_bytes = total_lines = 0
    changed_middle_ids = baseline_ids = 0
    dictionary_path = a.out/'CEAROI_PHYS_LOG_document-unique-lines_v1.jsonl'
    streams_path = a.out/'CEAROI_PHYS_LOG_document-snapshot-deltas_v1.jsonl'
    custody_path = a.out/'CEAROI_PHYS_LOG_document-snapshot-custody_v1.jsonl'
    with dictionary_path.open('w', encoding='utf-8', newline='\n') as dictionary, \
         streams_path.open('w', encoding='utf-8', newline='\n') as streams, \
         custody_path.open('w', encoding='utf-8', newline='\n') as custody:
        for family, identities in selected.items():
            previous_ids, previous_sha = [], None
            family_bytes = family_lines = family_new = family_delta = 0
            failures = []
            # Size/path is a deterministic compression order, NOT chronology.
            ordered = sorted(identities.items(), key=lambda x: (int(x[1][0]['bytes']), x[0]))
            for expected_sha, aliases in ordered:
                row = aliases[0]
                path = ROOTS[row['root']]/row['path']
                try:
                    raw = path.read_bytes()
                    actual_sha = digest(raw)
                    assert actual_sha == expected_sha, ('changed_content_hash', actual_sha)
                    if len(raw) != int(row['bytes']):
                        catalog_size_mismatches.append(dict(path=str(path), sha256=expected_sha,
                            catalog_bytes=int(row['bytes']), actual_bytes=len(raw),
                            resolution='EXACT_FROZEN_HASH_MATCHES_CONTENT; inventory length was stale'))
                    # bytes.splitlines retains every original ending and BOM.
                    chunks = raw.splitlines(keepends=True)
                    assert b''.join(chunks) == raw
                    ids = []
                    new_ids = []
                    for line_number, chunk in enumerate(chunks, 1):
                        ident = unique.get(chunk)
                        if ident is None:
                            ident = len(unique)
                            offset = len(payload)
                            unique[chunk] = ident
                            payload.extend(chunk)
                            new_ids.append(ident)
                            emit(dictionary, dict(line_id=ident, offset=offset, bytes=len(chunk),
                                sha256=digest(chunk), first_source_sha256=expected_sha,
                                first_source_path=str(path), first_line=line_number,
                                display_utf8=chunk.decode('utf-8', errors='replace'),
                                semantic_review='NOT_REVIEWED_BY_EXTRACTION'))
                        ids.append(ident)
                    prefix = 0
                    while prefix < min(len(previous_ids), len(ids)) and previous_ids[prefix] == ids[prefix]:
                        prefix += 1
                    suffix = 0
                    while suffix < min(len(previous_ids)-prefix, len(ids)-prefix) and previous_ids[-1-suffix] == ids[-1-suffix]:
                        suffix += 1
                    middle = ids[prefix:len(ids)-suffix if suffix else len(ids)]
                    rebuilt_ids = previous_ids[:prefix] + middle + (previous_ids[len(previous_ids)-suffix:] if suffix else [])
                    assert rebuilt_ids == ids
                    # Independently recover bytes from the dictionary keys by ID.
                    by_id = [None] * len(unique)
                    for chunk, ident in unique.items():
                        by_id[ident] = chunk
                    reconstructed = b''.join(by_id[i] for i in rebuilt_ids)
                    assert len(reconstructed) == len(raw) and digest(reconstructed) == expected_sha
                    record = dict(family=family, source_sha256=expected_sha, bytes=len(raw), lines=len(ids),
                        previous_source_sha256=previous_sha, previous_lines=len(previous_ids),
                        keep_prefix_lines=prefix, remove_previous_middle_lines=len(previous_ids)-prefix-suffix,
                        insert_line_ids=middle, keep_suffix_lines=suffix, first_seen_line_ids=new_ids,
                        reconstruction_sha256=digest(reconstructed), reconstruction_exact=True,
                        order='SIZE_THEN_SHA256_COMPRESSION_ORDER_NOT_CHRONOLOGY',
                        semantic_review='NOT_REVIEWED_BY_EXTRACTION')
                    emit(streams, record)
                    emit(custody, dict(family=family, sha256=expected_sha, bytes=len(raw), lines=len(ids),
                        representative=str(path), aliases=[dict(root=x['root'], path=x['path'],
                        modified_utc=x['modified_utc'], coverage=x['coverage']) for x in aliases],
                        reconstruction_exact=True))
                    total_inputs += 1
                    total_source_bytes += len(raw)
                    total_lines += len(ids)
                    family_bytes += len(raw)
                    family_lines += len(ids)
                    family_new += len(new_ids)
                    family_delta += len(middle)
                    if previous_sha is None:
                        baseline_ids += len(middle)
                    else:
                        changed_middle_ids += len(middle)
                    previous_ids, previous_sha = ids, expected_sha
                except Exception as exc:
                    error = dict(family=family, path=str(path), expected_sha256=expected_sha,
                                 error=type(exc).__name__ + ': ' + str(exc))
                    errors.append(error)
                    failures.append(error)
            summaries.append(dict(family=family, selected_hashes=len(identities),
                selected_alias_paths=sum(map(len, identities.values())), source_bytes=family_bytes,
                source_lines=family_lines, first_seen_unique_lines=family_new,
                baseline_and_replacement_line_ids=family_delta, errors=failures))
    binary = a.out/'CEAROI_PHYS_LOG_document-unique-lines_v1.bin'
    binary.write_bytes(payload)
    outputs = [dict(path=str(p), bytes=p.stat().st_size, sha256=digest(p.read_bytes()))
               for p in (binary, dictionary_path, streams_path, custody_path)]
    result = dict(passed=not errors, catalog=dict(path=str(CATALOG), sha256=CATALOG_SHA),
        selected_source_identities=total_inputs, source_bytes_read=total_source_bytes,
        original_line_occurrences=total_lines, unique_line_count=len(unique), unique_line_bytes=len(payload),
        baseline_line_ids=baseline_ids, nonbaseline_replacement_line_ids=changed_middle_ids,
        families=summaries, errors=errors, catalog_size_mismatches=catalog_size_mismatches, outputs=outputs,
        elapsed_seconds=time.perf_counter()-started, terrain_generated=False,
        source_imports_or_historical_commands_executed=False,
        semantic_review_complete=False, all_author_decisions_reconciled=False,
        custody='Raw dictionaries/text remain local F evidence. Compression order is not authority chronology.')
    (a.out/'CEAROI_PHYS_LOG_document-snapshot-summary_v1.json').write_text(
        json.dumps(result, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


if __name__ == '__main__':
    dispatch(main)
