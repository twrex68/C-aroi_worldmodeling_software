"""Reconstruct two assigned documentary families and expose lossless reading blocks."""
import hashlib
import json
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

BASE=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/hist_r2/out')
FAMILIES={'CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md','CEAROI_S12_HANDOFF_2026-09-26b.md'}
REVIEWED_BLOCKS=set(range(30))


def main(a):
    assert declared.record()['declaration']['no_world_region']
    dictionary=[json.loads(v) for v in (BASE/'CEAROI_PHYS_LOG_document-unique-lines_v1.jsonl').read_text(encoding='utf-8').splitlines()]
    binary=(BASE/'CEAROI_PHYS_LOG_document-unique-lines_v1.bin').read_bytes()
    lines={r['line_id']:binary[r['offset']:r['offset']+r['bytes']] for r in dictionary}
    deltas=[json.loads(v) for v in (BASE/'CEAROI_PHYS_LOG_document-snapshot-deltas_v1.jsonl').read_text(encoding='utf-8').splitlines()]
    custody=[json.loads(v) for v in (BASE/'CEAROI_PHYS_LOG_document-snapshot-custody_v1.jsonl').read_text(encoding='utf-8').splitlines()]
    seen=set();seen_text={};text_aliases=[];previous={};records=[];chunks=[];current=''
    for r in deltas:
        if r['family'] not in FAMILIES:continue
        old=previous.get(r['family'],[]);prefix=r['keep_prefix_lines'];suffix=r['keep_suffix_lines']
        ids=old[:prefix]+r['insert_line_ids']+(old[-suffix:] if suffix else [])
        raw=b''.join(lines[i] for i in ids)
        assert hashlib.sha256(raw).hexdigest()==r['source_sha256']
        deleted=old[prefix:len(old)-suffix if suffix else len(old)]
        record=dict(**r,removed_line_ids=deleted,source_line_ids=ids,
            context_prefix_ids=old[max(0,prefix-3):prefix],context_suffix_ids=old[len(old)-suffix:len(old)-suffix+3] if suffix else [],
            matching_custody=[c for c in custody if c.get('sha256')==r['source_sha256']])
        records.append(record);previous[r['family']]=ids
        heading='\nSNAPSHOT '+r['family']+' SHA '+r['source_sha256']+'\n'
        heading+='prefix '+str(prefix)+' remove '+str(len(deleted))+' insert '+str(len(r['insert_line_ids']))+' suffix '+str(suffix)+'; SIZE/SHA ORDER NOT CHRONOLOGY\n'
        current+=heading
        for source_line,line_id in enumerate(ids,1):
            if line_id in seen:continue
            seen.add(line_id)
            text=lines[line_id].decode('utf-8-sig',errors='strict')
            body=text.rstrip('\r\n')
            if body in seen_text:
                text_aliases.append(dict(line_id=line_id,equivalent_body_line_id=seen_text[body],line_ending_only_difference=True))
                continue
            seen_text[body]=line_id
            entry='[id '+str(line_id)+' source-line '+str(source_line)+'] '+body+'\n'
            if len(current)+len(entry)>22000:
                chunks.append(current);current=''
            current+=entry
    if current:chunks.append(current)
    for n,text in enumerate(chunks):
        (a.out/('CEAROI_PHYS_LOG_historical-topography-reading-%03d_v1.txt'%n)).write_text(text,encoding='utf-8')
    result=dict(snapshots=records,reading_blocks=len(chunks),first_seen_lines=len(seen),distinct_line_bodies=len(seen_text),line_ending_aliases=text_aliases,
        unique_text_bytes=sum(len(lines[i]) for i in seen),semantic_review='NOT_ESTABLISHED_BY_RECONSTRUCTION',
        order='SIZE_SHA_COMPRESSION_ORDER_NOT_AUTHORITY_CHRONOLOGY',world_cells_read=0,target_imports=0)
    (a.out/'CEAROI_PHYS_LOG_historical-topography-reading-index_v1.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    assert REVIEWED_BLOCKS==set(range(len(chunks)))
    coverage=[]
    for r in records:
        assert len(r['matching_custody'])==1
        c=r['matching_custody'][0]
        coverage.append(dict(family=r['family'],path=c['representative'],sha256=r['source_sha256'],bytes=r['bytes'],lines=r['lines'],
            aliases=c['aliases'],semantic_review='COMPLETE_DOCUMENT_BASELINE_AND_ALL_LITERAL_DELTAS_READ',
            scope='All30 assigned reading blocks read; repeated exact line bodies referenced in lossless per-snapshot sequence; CR/LF-only variants mapped separately',
            reconstruction_exact=True,capture_order='SIZE_SHA_NOT_CHRONOLOGY',
            currentness='HISTORICAL_DOCUMENTARY_EVIDENCE_NOT_PRESENT_AUTHORITY',execution='NOT_REVERIFIED_BY_DOCUMENT_READING'))
    target=Path(__file__).with_name('CEAROI_PHYS_LOG_historical-topography-semantic-coverage_v1.json')
    target.write_text(json.dumps(dict(schema='historical-topography-semantic-coverage-v1',snapshots=coverage,
        source_capture=str(BASE),reading_capture=str(a.out),reading_blocks=30,raw_unique_lines=len(seen),
        distinct_line_bodies=len(seen_text),world_cells_read=0,target_imports=0,target_executions=0),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(snapshots=len(records),blocks=len(chunks),unique_lines=len(seen),unique_bytes=result['unique_text_bytes'])),flush=True)


if __name__=='__main__':dispatch(main)
