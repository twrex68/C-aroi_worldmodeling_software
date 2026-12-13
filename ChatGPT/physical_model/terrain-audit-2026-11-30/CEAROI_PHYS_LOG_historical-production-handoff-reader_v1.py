"""Display exact frozen30 LP handoff bodies/context, no commands executed."""
import argparse
import difflib
import hashlib
import json
import sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
HERE=Path(__file__).parent
RAW=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/hist_r2/out')
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(n):return [json.loads(x) for x in (RAW/n).read_text(encoding='utf-8').splitlines()]
dictionary={r['line_id']:r for r in rows('CEAROI_PHYS_LOG_document-unique-lines_v1.jsonl')}
blob=(RAW/'CEAROI_PHYS_LOG_document-unique-lines_v1.bin').read_bytes()
chunks={i:blob[r['offset']:r['offset']+r['bytes']] for i,r in dictionary.items()}
custody={r['sha256']:r for r in rows('CEAROI_PHYS_LOG_document-snapshot-custody_v1.jsonl')}
snapshots=[];old=[]
for r in rows('CEAROI_PHYS_LOG_document-snapshot-deltas_v1.jsonl'):
    if r['family']!='CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md':continue
    p,s=r['keep_prefix_lines'],r['keep_suffix_lines'];ids=old[:p]+r['insert_line_ids']+(old[-s:] if s else [])
    b=b''.join(chunks[i] for i in ids)
    assert len(b)==r['bytes'] and sha(b)==r['source_sha256']
    removed=old[p:len(old)-s if s else len(old)]
    snapshots.append(dict(sha256=r['source_sha256'],bytes=len(b),lines=len(ids),
        previous_sha256=r['previous_source_sha256'],prefix=p,suffix=s,
        removed_ids=removed,inserted_ids=r['insert_line_ids'],line_ids=ids,
        representative=custody[r['source_sha256']]['representative'],aliases=custody[r['source_sha256']]['aliases'],reconstruction_exact=True))
    old=ids
assert len(snapshots)==30
used=sorted({i for r in snapshots for i in r['line_ids']})
assert all(sha(chunks[i])==dictionary[i]['sha256'] for i in used)
mapping=dict(state='CUSTODY_ONLY_PENDING_MANUAL_BODY_READING',order='SIZE_SHA_COMPRESSION_NOT_AUTHORITY_CHRONOLOGY',
    raw_directory=str(RAW),identities=30,aliases=sum(len(r['aliases']) for r in snapshots),
    bytes=sum(r['bytes'] for r in snapshots),occurrences=sum(r['lines'] for r in snapshots),
    unique_ids=used,unique_bytes=sum(len(chunks[i]) for i in used),assigned_firstseen_ids=list(range(5907,6132)),snapshots=snapshots)
(HERE/'CEAROI_PHYS_LOG_historical-production-handoff-context_v1.json').write_text(json.dumps(mapping,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
ap=argparse.ArgumentParser();ap.add_argument('--start',type=int,default=0);ap.add_argument('--count',type=int,default=20);ap.add_argument('--contexts',action='store_true');ap.add_argument('--close-after-manual-reading',action='store_true');a=ap.parse_args()
if a.close_after_manual_reading:
    assert set(used)==set(range(5907,6132))|{1,68}
    changes=[];old=[]
    for j,r in enumerate(snapshots):
        ops=difflib.SequenceMatcher(None,old,r['line_ids'],autojunk=False).get_opcodes()
        edits=[dict(op=tag,old_lines=[i+1,k],new_lines=[l+1,n],removed_ids=old[i:k],inserted_ids=r['line_ids'][l:n]) for tag,i,k,l,n in ops if tag!='equal']
        changes.append(dict(source_sha256=r['sha256'],previous_sha256=r['previous_sha256'],all_literal_changes=edits))
        old=r['line_ids']
    result=dict(state='COMPLETE_FINITE30_FULL_BASELINE_AND_ALL_LITERAL_DELTA_CONTEXT_READING',
        context_map_sha256=sha((HERE/'CEAROI_PHYS_LOG_historical-production-handoff-context_v1.json').read_bytes()),
        raw_directory=str(RAW),identities=30,aliases=mapping['aliases'],source_bytes=mapping['bytes'],source_line_occurrences=mapping['occurrences'],
        exact_unique_lines_read=227,assigned_firstseen_lines_read=225,additional_shared_lines_read=[1,68],unique_line_bytes=mapping['unique_bytes'],
        captured_baseline_and_replacement_occurrences=sum(len(r['inserted_ids']) for r in snapshots),
        actual_literal_body_review=True,all30_whole_byte_reconstructions_exact=True,source_currentness_inferred=False,
        historical_commands_executed=False,terrain_generated=False,registry_changed=False,
        line_records=[dict(line_id=i,sha256=dictionary[i]['sha256'],bytes=dictionary[i]['bytes'],first_source_sha256=dictionary[i]['first_source_sha256'],first_source_path=dictionary[i]['first_source_path'],first_line=dictionary[i]['first_line'],semantic_review='FULL_LITERAL_LINE_AND_ORDERED_SNAPSHOT_CONTEXT_READ') for i in used],
        snapshots=[dict(sha256=r['sha256'],representative=r['representative'],aliases=r['aliases'],bytes=r['bytes'],lines=r['lines'],semantic_review='FULL_BASELINE_OR_ALL_LITERAL_DELTAS_WITH_CONTEXT_READ') for r in snapshots],
        ordered_literal_changes=changes,
        limits=['Historical handoff claims are documentary, primary approvals/run receipts remain separate','Current authority is not derived from filename/suffix/mtime or compression order','Bounded component acceptance does not imply full LP or current50m acceptance'])
    out=HERE/'CEAROI_PHYS_LOG_historical-production-handoff-semantic-coverage_v1.json'
    out.write_text(json.dumps(result,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in ('line_records','snapshots','ordered_literal_changes')},ensure_ascii=False))
elif a.contexts:
    print(json.dumps({k:v for k,v in mapping.items() if k not in ('snapshots','unique_ids','assigned_firstseen_ids')},ensure_ascii=False))
    old=[]
    for j,r in enumerate(snapshots):
        current=r['line_ids']
        changes=[]
        for tag,i,k,l,n in difflib.SequenceMatcher(None,old,current,autojunk=False).get_opcodes():
            if tag!='equal':changes.append(dict(op=tag,old_lines=[i+1,k],new_lines=[l+1,n],removed_ids=old[i:k],inserted_ids=current[l:n]))
        print(json.dumps(dict(index=j,sha256=r['sha256'],prefix=r['prefix'],suffix=r['suffix'],changes=changes),ensure_ascii=False))
        old=current
else:
    for j,i in enumerate(used[a.start:a.start+a.count],a.start):
        r=dictionary[i];print('USED_INDEX',j,'LID',i,'FIRST_SOURCE',r['first_source_sha256'],'LINE',r['first_line']);print(chunks[i].decode('utf-8-sig'))
