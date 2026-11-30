"""Bind actual complete S11 source readings to retained and fresh byte identities."""
import hashlib
import json
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main(a):
    assert declared.record()['declaration']['no_world_region']
    index=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/spatchcapture_r1/out/CEAROI_PHYS_LOG_s11-source-reading-index_v1.json')
    idx=json.loads(index.read_text(encoding='utf-8'))
    note=Path(__file__).parent/'CEAROI_PHYS_LOG_s11-source-evidence_v1.md'
    text=note.read_text(encoding='utf-8')
    assert '\u2014' not in text
    assert idx['identities']==19 and len(idx['packets'])==10
    for p in idx['packets']:
        assert sha(Path(p['path']))==p['sha256']
    known=set()
    records=[]
    for row in idx['records']:
        assert sha(Path(row['path']))==sha(Path(row['retained_original']))==row['sha256']
        assert Path(row['path']).stat().st_size==row['bytes']
        assert row['sha256'][:8] in text
        if row['mode']=='ALL_LITERAL_SOURCE_DELTAS':
            assert row['baseline_sha256'] in known
        else:
            assert row['mode']=='FULL_BASELINE' and row['baseline_sha256'] is None
        known.add(row['sha256'])
        records.append(dict(row,state='COMPLETE_LITERAL_BODY_READ',evidence=note.name,
            target_execution='NOT_RUN_BY_AUDIT',physical_acceptance='NOT_INFERRED'))
    result=dict(records=records,identities=19,source_bytes=idx['source_bytes'],
        evidence_sha256=sha(note),index=str(index),index_sha256=sha(index),
        semantic_basis='Root read all literal lines of packets000-009 and all complete baselines/deltas.',
        fresh_source_hashes=19,packet_hashes=10,all_project_source_complete=False,
        targets_imported=0,targets_executed=0,world_cells_read=0)
    (a.out/'CEAROI_PHYS_LOG_s11-source-coverage_v1.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(identities=19,packets=10,source_bytes=idx['source_bytes'])))


if __name__=='__main__':
    dispatch(main)
