"""Index exact documentary passages for Phase A, without judging their authority."""
import collections
import csv
import hashlib
import json
import re
import time
from pathlib import Path

from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch
from world_model.safe_io import file_identity


TOPIC = re.compile(r'terrain|topograph|elevat|erosion|geomorph|fjord|bathym|hydrolog|drainage|mountain|canyon|landform|plain|sill|coast|g9_|L[0-8]', re.I)
EVENT = re.compile(r'author|ruling|decision|fail|held|refus|accept|approv|supersed|stop|passed|open|defer|debt|risk|reject|attempt|unviable|salvage|source|version', re.I)
NOTE_NAME = re.compile(r'derivation|version.?log|risk|session|handoff|audit|ruling|decision|manifest|report|readme|readiness|failure|reassess|diagnos|canon|brief|continu|state|checkpoint|work\.md|notes|plan|constraint', re.I)


def main(a):
    assert declared.record()['declaration']['no_world_region']
    pointer = json.loads(Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/INVENTORY_CURRENT.json').read_text(encoding='utf-8-sig'))
    assert pointer['complete']
    directory = Path(pointer['directory'])
    summary_path = directory/'CEAROI_PHYS_LOG_inventory-summary_v1.json'
    inventory_path = directory/'CEAROI_PHYS_LOG_file-inventory_v1.csv'
    summary = json.loads(summary_path.read_text(encoding='utf-8-sig'))
    roots = {r['name']:Path(r['path']) for r in summary['roots']}
    counts, seen, errors = collections.Counter(), {}, []
    catalog_path = a.out/'CEAROI_PHYS_LOG_notes-catalog_v1.csv'
    passages_path = a.out/'CEAROI_PHYS_LOG_notes-passages_v1.jsonl'
    started = time.perf_counter()
    with inventory_path.open(encoding='utf-8-sig', newline='') as stream, \
         catalog_path.open('w', encoding='utf-8', newline='') as catalog, \
         passages_path.open('w', encoding='utf-8') as passages:
        writer = csv.DictWriter(catalog, fieldnames=['root','path','modified_utc','bytes','sha256','role','coverage','passage_count'])
        writer.writeheader()
        for row in csv.DictReader(stream):
            suffix = Path(row['path']).suffix.lower()
            if row['kind'] != 'record' or suffix not in {'.md','.txt'}:
                continue
            counts['text_records_considered'] += 1
            if not NOTE_NAME.search(row['path']) and row['terrain_hint'] != 'True':
                counts['not_selected_by_path'] += 1
                continue
            path = roots[row['root']]/row['path']
            entry = {k:row[k] for k in ('root','path','modified_utc','bytes')}
            entry.update(sha256='', role='documentary candidate', coverage='', passage_count=0)
            try:
                if int(row['bytes']) > 16*1024*1024:
                    entry['coverage'] = 'EXPLICIT_SIZE_FOLLOWUP'
                    counts[entry['coverage']] += 1
                    writer.writerow(entry)
                    continue
                raw = path.read_bytes()
                sha = hashlib.sha256(raw).hexdigest()
                entry['sha256'] = sha
                if sha in seen:
                    entry.update(coverage='EXACT_TEXT_ALIAS', passage_count=seen[sha])
                    counts['aliases'] += 1
                    writer.writerow(entry)
                    continue
                encoding = 'utf-16' if raw.startswith((b'\xff\xfe', b'\xfe\xff')) else 'utf-8-sig'
                text = raw.decode(encoding, errors='replace')
                if not TOPIC.search(text):
                    entry['coverage'] = 'READ_NO_TERRAIN_TERM'
                    counts['no_terrain_term'] += 1
                    seen[sha] = 0
                    writer.writerow(entry)
                    continue
                lines = text.splitlines()
                intervals = []
                for index, line in enumerate(lines):
                    if EVENT.search(line) or line.startswith('#'):
                        lo, hi = max(0,index-2), min(len(lines),index+3)
                        if intervals and lo <= intervals[-1][1]:
                            intervals[-1][1] = hi
                        else:
                            intervals.append([lo,hi])
                for lo,hi in intervals:
                    passages.write(json.dumps(dict(sha256=sha, root=row['root'], path=row['path'],
                        first_line=lo+1, last_line=hi, exact_text='\n'.join(lines[lo:hi]),
                        authority='UNRECONCILED_DOCUMENTARY_EVIDENCE',
                        semantic_review='PENDING'), ensure_ascii=False)+'\n')
                seen[sha] = len(intervals)
                entry.update(coverage='FULL_TEXT_SCANNED_PASSAGES_EXTRACTED_NOT_SEMANTIC_REVIEW', passage_count=len(intervals))
                counts['unique_terrain_texts'] += 1
                counts['passages'] += len(intervals)
                counts['source_bytes_read'] += len(raw)
                writer.writerow(entry)
            except Exception as exc:
                entry['coverage'] = 'READ_ERROR'
                writer.writerow(entry)
                errors.append(dict(path=str(path), error=str(exc)))
    result = dict(input_inventory=dict(path=str(inventory_path), **file_identity(inventory_path)),
                  counts=dict(counts), errors=errors, elapsed_seconds=time.perf_counter()-started,
                  outputs=[dict(path=str(p), **file_identity(p)) for p in (catalog_path,passages_path)],
                  semantic_extraction_is_not_authority_reconciliation=True,
                  all_decisions_recovered=False, terrain_generated=False)
    (a.out/'CEAROI_PHYS_LOG_notes-coverage_v1.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')


if __name__ == '__main__':
    dispatch(main)
