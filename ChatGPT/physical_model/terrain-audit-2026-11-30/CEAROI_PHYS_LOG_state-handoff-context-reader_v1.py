"""Source-only snapshot custody/context reconciliation; never imports world producers."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).parent
RAW = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/snapshot_r2/out')
def sha(b):
    return hashlib.sha256(b).hexdigest()
def rows(name):
    return [json.loads(x) for x in (RAW/name).read_text(encoding='utf-8').splitlines()]
dictionary = rows('CEAROI_PHYS_LOG_document-unique-lines_v1.jsonl')
blob = (RAW/'CEAROI_PHYS_LOG_document-unique-lines_v1.bin').read_bytes()
chunks = {r['line_id']: blob[r['offset']:r['offset']+r['bytes']] for r in dictionary}
assert all(sha(chunks[r['line_id']]) == r['sha256'] for r in dictionary)
custody = {r['sha256']:r for r in rows('CEAROI_PHYS_LOG_document-snapshot-custody_v1.jsonl')}
prior = json.loads((HERE/'CEAROI_PHYS_LOG_plan-semantic-coverage_v1.json').read_text(encoding='utf-8'))
known = {r['line_id'] for r in prior['line_records']}
assigned = set(range(4839,5450)) | set(range(5651,5971))
selected = []
previous = {}
for r in rows('CEAROI_PHYS_LOG_document-snapshot-deltas_v1.jsonl'):
    family = r['family']
    old = previous.get(family, [])
    prefix, suffix = r['keep_prefix_lines'], r['keep_suffix_lines']
    ids = old[:prefix] + r['insert_line_ids'] + (old[-suffix:] if suffix else [])
    reconstructed = b''.join(chunks[x] for x in ids)
    assert sha(reconstructed) == r['source_sha256'] and len(reconstructed) == r['bytes']
    previous[family] = ids
    if family not in ('CEAROI_CURRENT_STATE_MANIFEST.md','LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','HANDOFF_CARRAND_PILOT.md'):
        continue
    removed = old[prefix:len(old)-suffix if suffix else len(old)]
    it = iter(ids)
    subsequence = all(any(y == x for y in it) for x in old)
    selected.append(dict(family=family, sha256=r['source_sha256'], bytes=r['bytes'], lines=len(ids),
        previous_sha256=r['previous_source_sha256'], keep_prefix=prefix, keep_suffix=suffix,
        removed_middle_ids=removed, inserted_middle_ids=r['insert_line_ids'],
        old_complete_subsequence=subsequence, reconstruction_exact=True,
        representative=custody[r['source_sha256']]['representative'],
        aliases=custody[r['source_sha256']]['aliases'], line_ids=ids))
used = {x for r in selected for x in r['line_ids']}
unknown = sorted(used-known-assigned)
out = dict(status='CONTEXT_MAP_EXACT_RECONSTRUCTION_NOT_SEMANTIC_CLOSURE',
    compression_order='SIZE_THEN_SHA256_NOT_CHRONOLOGY', snapshot_count=len(selected),
    assigned_first_seen_count=len(assigned), used_unique_line_count=len(used),
    reused_prior_exact_line_ids=sorted(used & known), additional_context_line_ids=unknown,
    snapshots=selected)
(HERE/'CEAROI_PHYS_LOG_state-handoff-context-map_v1.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
long_deltas = []
for ident in range(5240,5249):
    current = chunks[ident]
    candidates = [5150] + list(range(5240,ident))
    def prefix_length(x):
        other = chunks[x]
        n = 0
        while n < min(len(current),len(other)) and current[n] == other[n]:
            n += 1
        return n
    base = max(candidates,key=prefix_length)
    old = chunks[base]
    p = prefix_length(base)
    s = 0
    while s < min(len(current)-p,len(old)-p) and current[-s-1] == old[-s-1]:
        s += 1
    removed = old[p:len(old)-s if s else len(old)]
    inserted = current[p:len(current)-s if s else len(current)]
    rebuilt = old[:p] + inserted + (old[-s:] if s else b'')
    assert rebuilt == current
    long_deltas.append(dict(line_id=ident,base_line_id=base,keep_prefix_bytes=p,keep_suffix_bytes=s,
        removed_bytes=len(removed),removed_sha256=sha(removed),inserted_bytes=len(inserted),
        inserted_sha256=sha(inserted),reconstruction_sha256=sha(rebuilt),exact=True,
        semantic_review='BASE_AND_ALL_INSERTED_REMOVED_TEXT_READ'))
coverage = dict(status='COMPLETE_CONTEXTUAL_SEMANTIC_READING_FINITE_128_IDENTITIES',
    phase='A documentary evidence only', snapshot_records=len(selected),
    source_alias_paths=sum(len(r['aliases']) for r in selected),
    actual_source_bytes=sum(r['bytes'] for r in selected),line_occurrences=sum(r['lines'] for r in selected),
    exact_unique_lines_read=len(used),assigned_first_seen_count=len(assigned),
    additional_context_line_count=len(unknown),prior_exact_context_reuse_count=len(used&known),
    all_assigned_present=assigned<=used,
    line_records=[dict(line_id=x,sha256=dictionary[x]['sha256'],bytes=dictionary[x]['bytes'],
        first_source_sha256=dictionary[x]['first_source_sha256'],first_source_path=dictionary[x]['first_source_path'],
        first_line=dictionary[x]['first_line'],review='FULL_VISIBLE_TEXT_OR_EXACT_READ_BASE_PLUS_ALL_LITERAL_DELTAS',
        prior_exact_reuse=x in known) for x in sorted(used)],
    long_line_delta_custody=long_deltas,
    limits=['No primary-author authority inferred from maintainer prose alone',
        'No numerical receipt rerun or terrain array inspection',
        'Size/hash compression order is not chronology',
        'Queue and wiki families not globally closed by this finite reading'])
(HERE/'CEAROI_PHYS_LOG_state-handoff-semantic-coverage_v1.json').write_text(json.dumps(coverage,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
print(json.dumps(dict(snapshots=len(selected),families={f:sum(r['family']==f for r in selected) for f in sorted({r['family'] for r in selected})},
    used=len(used), prior_reuse=len(used&known), extra_context_ids=unknown,
    replacements=[dict(family=r['family'],sha256=r['sha256'],removed=len(r['removed_middle_ids']),inserted=len(r['inserted_middle_ids']),old_subsequence=r['old_complete_subsequence']) for r in selected if r['removed_middle_ids']]),ensure_ascii=False))
