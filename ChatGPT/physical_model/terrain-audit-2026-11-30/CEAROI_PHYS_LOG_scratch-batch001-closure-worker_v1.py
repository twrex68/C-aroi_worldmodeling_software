"""Verify frozen source custody and record the already completed literal reading."""
import collections
import hashlib
import json
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

MAIN = Path('C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding')
INDEX = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/scratchone_r1/out/CEAROI_PHYS_LOG_scratch-batch001-reading-index_v1.json')

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def main(a):
    assert declared.record()['declaration']['no_world_region']
    assert sha(INDEX.read_bytes()) == '482688a58395bb0ba9f99979fd0187e6e34c9d54a10c093467933320ef9acb4b'
    index = json.loads(INDEX.read_text(encoding='utf-8'))
    assert index['identity_count'] == 137 and index['source_bytes'] == 940872
    assert index['blocks'] == 58 and not index['capture_errors']
    rows = []; known = set(); errors = []
    for item in index['identities']:
        h = item['sha256']; raw = Path(item['original']['source_capture_path']).read_bytes()
        assert sha(raw) == h and len(raw) == item['bytes']
        if item['baseline_sha256']:
            assert item['mode'] == 'ALL_LITERAL_SOURCE_DELTAS' and item['baseline_sha256'] in known
        else:
            assert item['mode'] == 'FULL_BASELINE'
        aliases = []
        for alias in item['aliases']:
            if not alias.startswith('PROJECT:'):
                continue
            p = MAIN / alias[len('PROJECT:'):].replace('\\', '/')
            try:
                candidate = p.read_bytes()
                aliases.append(dict(alias=alias,path=str(p),bytes=len(candidate),sha256=sha(candidate),matches=sha(candidate)==h and len(candidate)==item['bytes']))
            except OSError as exc:
                aliases.append(dict(alias=alias,path=str(p),error=str(exc),matches=False))
        if not any(x['matches'] for x in aliases):
            errors.append(dict(sha256=h,kind='NO_FRESH_EXACT_ALIAS',aliases=aliases))
        rows.append(dict(sha256=h,path=item['path'],bytes=item['bytes'],aliases=item['aliases'],family=item['family'],
            semantic_review='COMPLETE_SOURCE_BODY_READ' if item['mode']=='FULL_BASELINE' else 'COMPLETE_LITERAL_BASELINE_AND_ALL_DELTAS_READ',
            baseline_sha256=item['baseline_sha256'],source_capture_path=item['original']['source_capture_path'],
            fresh_alias_checks=aliases,reading_packets=[n for n,hs in enumerate(index['block_sources']) if h in hs]))
        known.add(h)
    packets = []
    for n in range(58):
        p = INDEX.parent / ('CEAROI_PHYS_LOG_scratch-batch001-reading-%03d_v1.txt' % n)
        raw = p.read_bytes(); packets.append(dict(index=n,path=str(p),bytes=len(raw),sha256=sha(raw)))
    assert len(known)==137 and len({x['family'] for x in rows})==109 and not errors, errors
    result=dict(scope='PARENT_FROZEN_CORRECTED_SCRATCH_BATCH001_ONLY',index=str(INDEX),index_sha256=sha(INDEX.read_bytes()),
        frozen_scope=index['frozen_scope'],frozen_scope_sha256=index['frozen_scope_sha256'],
        family_reconciliation=index['family_reconciliation'],family_reconciliation_sha256=index['family_reconciliation_sha256'],
        semantic_reading='Original r1 packets000-057 fully read, including every embedded payload and every literal delta. Optional r2 representation unused.',
        identities=137,source_bytes=940872,families=109,states=dict(collections.Counter(x['semantic_review'] for x in rows)),records=rows,
        packets=packets,errors=errors,target_imports=0,target_executions=0,world_cells_read=0,
        source_presence_is_execution=False,currentness_or_acceptance_inferred=False,transitive_body_expansion=0)
    dest=a.out/'CEAROI_PHYS_LOG_scratch-batch001-source-coverage_v1.json'
    dest.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(identities=137,source_bytes=940872,families=109,states=result['states'],errors=errors,map_sha256=sha(dest.read_bytes()))),flush=True)

if __name__ == '__main__':
    dispatch(main)
