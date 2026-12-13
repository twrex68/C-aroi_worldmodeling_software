"""Frozen source-only author-queue context map; no producer imports."""
import hashlib
import json
from pathlib import Path
HERE=Path(__file__).parent
RAW=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/snapshot_r2/out')
def rows(n): return [json.loads(x) for x in (RAW/n).read_text(encoding='utf-8').splitlines()]
dictionary=rows('CEAROI_PHYS_LOG_document-unique-lines_v1.jsonl')
blob=(RAW/'CEAROI_PHYS_LOG_document-unique-lines_v1.bin').read_bytes()
chunks={r['line_id']:blob[r['offset']:r['offset']+r['bytes']] for r in dictionary}
def sha(x): return hashlib.sha256(x).hexdigest()
assert all(sha(chunks[r['line_id']])==r['sha256'] for r in dictionary)
custody={r['sha256']:r for r in rows('CEAROI_PHYS_LOG_document-snapshot-custody_v1.jsonl')}
known=set()
for n in ('plan','state-handoff'):
    p=json.loads((HERE/('CEAROI_PHYS_LOG_'+n+'-semantic-coverage_v1.json')).read_text(encoding='utf-8'))
    known.update(r['line_id'] for r in p['line_records'])
selected=[]
old=[]
for r in rows('CEAROI_PHYS_LOG_document-snapshot-deltas_v1.jsonl'):
    if r['family']!='AUTHOR_DECISION_QUEUE.md': continue
    p,s=r['keep_prefix_lines'],r['keep_suffix_lines']
    ids=old[:p]+r['insert_line_ids']+(old[-s:] if s else [])
    rebuilt=b''.join(chunks[x] for x in ids)
    assert len(rebuilt)==r['bytes'] and sha(rebuilt)==r['source_sha256']
    removed=old[p:len(old)-s if s else len(old)]
    it=iter(ids)
    subseq=all(any(y==x for y in it) for x in old)
    selected.append(dict(sha256=r['source_sha256'],previous_sha256=r['previous_source_sha256'],
        bytes=r['bytes'],lines=len(ids),keep_prefix=p,keep_suffix=s,
        removed_middle_ids=removed,inserted_middle_ids=r['insert_line_ids'],old_complete_subsequence=subseq,
        line_ids=ids,reconstruction_exact=True,representative=custody[r['source_sha256']]['representative'],
        aliases=custody[r['source_sha256']]['aliases']))
    old=ids
assigned=set(range(3722,4839))
used={x for r in selected for x in r['line_ids']}
unknown=sorted(used-known-assigned)
result=dict(status='EXACT_CONTEXT_MAP_NOT_SEMANTIC_CLOSURE',order='SIZE_THEN_SHA256_NOT_CHRONOLOGY',
    identities=len(selected),aliases=sum(len(r['aliases']) for r in selected),
    actual_source_bytes=sum(r['bytes'] for r in selected),line_occurrences=sum(r['lines'] for r in selected),
    used_unique_line_count=len(used),reused_exact_line_ids=sorted(used&known),
    extra_context_line_ids=unknown,snapshots=selected)
(HERE/'CEAROI_PHYS_LOG_queue-context-map_v1.json').write_text(json.dumps(result,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
assert not unknown and assigned <= used
coverage=dict(status='COMPLETE_CONTEXTUAL_SEMANTIC_READING_FINITE_65_QUEUE_IDENTITIES',
    phase='A documentary evidence only',identities=len(selected),aliases=result['aliases'],
    actual_source_bytes=result['actual_source_bytes'],line_occurrences=result['line_occurrences'],
    exact_unique_lines_read=len(used),assigned_first_seen_count=len(assigned),
    exact_prior_reused_lines=len(used&known),newly_read_assigned_lines=len(assigned-known),
    additional_context_line_count=0,all_assigned_present=True,
    line_records=[dict(line_id=x,sha256=dictionary[x]['sha256'],bytes=dictionary[x]['bytes'],
        first_source_sha256=dictionary[x]['first_source_sha256'],first_source_path=dictionary[x]['first_source_path'],
        first_line=dictionary[x]['first_line'],review='FULL_VISIBLE_TEXT_READ',prior_exact_reuse=x in known)
        for x in sorted(used)],
    limits=['Queue labels/maintainer commentary are documentary authority claims, not independent primary approval',
        'Source choices, execution release, fixture success and final terrain acceptance remain separate',
        'No numerical receipts rerun or terrain arrays inspected',
        'No complete wiki-family semantic closure from this queue reading'])
(HERE/'CEAROI_PHYS_LOG_queue-semantic-coverage_v1.json').write_text(json.dumps(coverage,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k not in ('snapshots','reused_exact_line_ids')},ensure_ascii=False))
print(json.dumps([dict(sha256=r['sha256'],prefix=r['keep_prefix'],suffix=r['keep_suffix'],
    removed=len(r['removed_middle_ids']),inserted=len(r['inserted_middle_ids']),subsequence=r['old_complete_subsequence']) for r in selected if r['removed_middle_ids']],ensure_ascii=False))
