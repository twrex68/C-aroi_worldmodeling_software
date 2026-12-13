"""Source-audit span metadata only; no audited import or world-array access.

Direct metadata preparation is not attributed to an owned worker. The process
reader's combined owned finalizer checks exact original source custody and all
baseline dependencies; this writer declares only the manually read packet span.
"""
from pathlib import Path
import hashlib
import json

A = Path(__file__).resolve().parent
INDEX = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au121/code_r55/out/CEAROI_PHYS_LOG_scratch-process-remainder-source-reading-index_v1.json')
INDEX_SHA = '41792fe4d5ff0ca8c420b7228206bc91d646fcad82d42e810f1358817b9eb0e0'
INCOMING = '1f9eb55bbe72714564b398ec428b757f98407516beeace9daa7cdc6a0eb6ce2f'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    assert sha(INDEX) == INDEX_SHA
    index = json.loads(INDEX.read_text(encoding='utf-8-sig'))
    selected = [p for p in index['packets'] if 60 <= p['number'] <= 94]
    assert [p['number'] for p in selected] == list(range(60, 95))
    for p in selected:
        source = Path(p['path'])
        assert source.stat().st_size == p['bytes'] and sha(source) == p['sha256']
        assert len(source.read_text(encoding='utf-8')) == p['characters']
    touched = {s for p in selected for s in p['sources']}
    rows = []
    for r in index['identities']:
        if r['sha256'] not in touched:
            continue
        all_numbers = [p['number'] for p in index['packets'] if r['sha256'] in p['sources']]
        read_numbers = [p['number'] for p in selected if r['sha256'] in p['sources']]
        rows.append(dict(r, packet_numbers=all_numbers, read_packet_numbers=read_numbers,
                         semantic_review='SCOPED_LITERAL_PACKET_SPANS_READ_AWAIT_COMBINED_CUSTODY',
                         source_body_promoted=False))
    assert len(rows) == len(touched)
    notes = A/'CEAROI_PHYS_LOG_scratch-complement-conversation-reading-progress_v1.md'
    result = dict(scope='Fixed scratch269 complement: manually read packets060-094 only',
                  source_index=str(INDEX), source_index_sha256=INDEX_SHA,
                  packet_range_inclusive=[60, 94], packet_count=len(selected),
                  packet_bytes=sum(p['bytes'] for p in selected),
                  packet_characters=sum(p['characters'] for p in selected),
                  touched_source_identities=len(rows), packets=selected, records=rows,
                  reading_progress=dict(path=str(notes), sha256=sha(notes)),
                  incoming_partial=dict(sha256=INCOMING, earlier_packets=[59],
                                        current_tail_packets=[60], earlier_reader='audit_data_lineage'),
                  outgoing_partial=None, all_assigned_literal_spans_read=True,
                  independent_whole_source_promotions=0,
                  combined_finalizer_owner='audit_process_literature',
                  custody_scope='Packet hashes fresh here; full original source hashes/baseline chain checked by combined finalizer',
                  execution_attribution='Direct source-metadata writer only, not an owned numerical worker',
                  audited_target_imports=0, audited_target_executions=0,
                  world_arrays_opened=0, scientific_acceptance=False,
                  current_authority_adopted=False)
    path = A/'CEAROI_PHYS_LOG_scratch-complement-conversation-span-coverage_v1.json'
    path.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(dict(path=str(path), sha256=sha(path), packet_count=len(selected),
                          touched_source_identities=len(rows), packet_bytes=result['packet_bytes'],
                          packet_characters=result['packet_characters'], notes_sha256=sha(notes))))


if __name__ == '__main__':
    main()
