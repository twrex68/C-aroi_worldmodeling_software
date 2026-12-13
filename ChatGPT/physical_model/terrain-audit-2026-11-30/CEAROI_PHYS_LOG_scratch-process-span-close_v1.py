"""Source-only custody for the actually read packet000-029 span."""
import hashlib
import json
import re
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

A = Path('C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/.claude/worktrees/obligations-registry/ChatGPT/physical_model/terrain-audit-2026-11-30')
INDEX = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au121/code_r55/out/CEAROI_PHYS_LOG_scratch-process-remainder-source-reading-index_v1.json')

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main(a):
    assert declared.record()['declaration']['no_world_region']
    assert sha(INDEX) == '41792fe4d5ff0ca8c420b7228206bc91d646fcad82d42e810f1358817b9eb0e0'
    j = json.loads(INDEX.read_text(encoding='utf-8-sig'))
    progress = A/'CEAROI_PHYS_LOG_scratch-process-remainder-read-progress_v1.txt'
    read = {int(v) for v in re.findall(r'^(\d+) COMPLETE$', progress.read_text(encoding='utf-8-sig'), re.M)}
    assert read == set(range(30)), sorted(read)
    note = A/'CEAROI_PHYS_LOG_scratch-process-remainder-source-evidence_v1.md'
    selected = [p for p in j['packets'] if p['number'] in read]
    for p in selected:
        q = Path(p['path'])
        assert sha(q) == p['sha256'] and q.stat().st_size == p['bytes']
    span = {}
    for p in j['packets']:
        for s in p['sources']:
            span.setdefault(s, []).append(p['number'])
    touched = {s for p in selected for s in p['sources']}
    records = []
    for r in j['identities']:
        if r['sha256'] not in touched:
            continue
        assert sha(Path(r['path'])) == r['sha256']
        raw = Path(r['source_capture_path'])
        assert sha(raw) == r['sha256'] and raw.stat().st_size == r['bytes']
        packets = span[r['sha256']]
        records.append(dict(r, packet_numbers=packets,
            read_packet_numbers=sorted(set(packets)&read),
            semantic_review='PACKET_SPAN_COMPLETE_SOURCE_CLOSURE_PENDING_TEAM',
            body_in_own_span=set(packets)<=read,
            own_span_note=note.name))
    result = dict(scope='EXACT_FROZEN269_PACKET000_029_ACTUAL_READING_ONLY',
        index=str(INDEX), index_sha256=sha(INDEX),
        evidence_note=note.name, evidence_note_sha256=sha(note),
        packets=selected, records=records, touched_identities=len(records),
        complete_packet_containment=sum(r['body_in_own_span'] for r in records),
        target_imports=0, target_executions=0, world_cells_read=0,
        no_shared_or_whole269_promotions=True)
    (a.out/'CEAROI_PHYS_LOG_scratch-process-span-coverage_v1.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps(dict(touched=len(records), contained=result['complete_packet_containment'], packets=len(selected))))

if __name__ == '__main__':
    dispatch(main)
