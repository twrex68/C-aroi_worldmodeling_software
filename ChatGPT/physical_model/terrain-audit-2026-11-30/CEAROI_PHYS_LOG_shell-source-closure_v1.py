"""Reconcile all70 actually read shell packets with401 exact source bodies."""
import hashlib
import json
from collections import Counter
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(a):
    assert declared.record()['declaration']['no_world_region']
    audit = Path(__file__).parent
    index = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/shellcapture_r1/out/CEAROI_PHYS_LOG_shell-source-reading-index_v1.json')
    assert sha(index) == 'f4b065354d37fe45a383058bac51e944fbbdb7d48a261ed19fc2bec06d067a86'
    idx = json.loads(index.read_text(encoding='utf-8'))
    assert idx['identities'] == len(idx['records']) == 401
    assert len(idx['packets']) == 70
    notes = [audit / n for n in (
        'CEAROI_PHYS_LOG_shell-source-reading-progress_v1.md',
        'CEAROI_PHYS_LOG_shell-data-span-evidence_v1.md',
        'CEAROI_PHYS_LOG_shell-conversation-reading-progress_v1.md',
        'CEAROI_PHYS_LOG_shell-conversation-source-evidence_v1.md')]
    note_text = '\n'.join(p.read_text(encoding='utf-8') for p in notes)
    data_map = audit / 'CEAROI_PHYS_LOG_shell-data-span-coverage_v1.json'
    data_rows = json.loads(data_map.read_text(encoding='utf-8'))['records']
    note_text += '\n'.join(r['sha256'] + ' ' + r['semantic_note'] for r in data_rows)
    assert '\u2014' not in note_text
    spans = {}
    assignments = [(0,29,'root'),(30,49,'lineage'),(50,69,'conversation')]
    for number, packet in enumerate(idx['packets']):
        assert sha(Path(packet['path'])) == packet['sha256']
        owner = next(name for first,last,name in assignments if first <= number <= last)
        for identity in packet['sources']:
            spans.setdefault(identity, []).append(dict(packet=number, reader=owner))
    known = set()
    records = []
    for row in idx['records']:
        assert row['sha256'][:8] in note_text, ('missing semantic note', row['sha256'])
        p = Path(row['path'])
        assert sha(p) == sha(Path(row['retained_original'])) == row['sha256']
        assert p.stat().st_size == row['bytes']
        if row['mode'] == 'ALL_LITERAL_SOURCE_DELTAS':
            assert row['baseline_sha256'] in known
        else:
            assert row['mode'] == 'FULL_BASELINE' and row['baseline_sha256'] is None
        known.add(row['sha256'])
        records.append(dict(sha256=row['sha256'], path=str(p), bytes=row['bytes'],
            aliases=row['aliases'], state='COMPLETE_LITERAL_BODY_READ',
            review_mode=row['mode'], baseline_sha256=row['baseline_sha256'],
            packet_readers=spans[row['sha256']], evidence=[p.name for p in notes],
            target_execution='NOT_RUN_BY_AUDIT', physical_acceptance='NOT_INFERRED'))
    assert len(known) == 401 and set(spans) == known
    modes = dict(Counter(r['review_mode'] for r in records))
    assert modes == {'FULL_BASELINE':138,'ALL_LITERAL_SOURCE_DELTAS':263}
    result = dict(records=records, identities=401, source_bytes=sum(r['bytes'] for r in records),
        index=str(index), index_sha256=sha(index),
        evidence_files=[dict(path=str(p), sha256=sha(p)) for p in notes + [data_map]],
        assignments=assignments, modes=modes, packet_hashes=70,
        semantic_basis='Root read000-029 and complete agent notes; lineage read030-049; conversation read050-069. Every literal line and cross-packet continuation read; dependency order checked.',
        complete_body_reading=True, all_project_source_complete=False,
        fresh_source_hashes=401, targets_imported=0, targets_executed=0, world_cells_read=0)
    (a.out / 'CEAROI_PHYS_LOG_shell-source-coverage_v1.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(identities=401, packets=70, modes=modes, source_bytes=result['source_bytes'])))


if __name__ == '__main__':
    dispatch(main)
