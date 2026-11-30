"""Source-only final custody validation after actual literal body reading."""
import hashlib
import json
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

A = Path(__file__).parent
SCOPE = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au121/code_r33/out/CEAROI_PHYS_LOG_scratch-source-scope_v1.json')
CONT = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au121/code_r36/out/CEAROI_PHYS_LOG_scratch-batch000-continuation-index_v1.json')
FAMILY = A/'CEAROI_PHYS_LOG_scratch-family-reconciliation_v1.json'
def sha(raw): return hashlib.sha256(raw).hexdigest()
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def progress(p): return {int(x) for x in p.read_text(encoding='utf-8-sig').splitlines() if x.strip()}

def main(a):
    assert declared.record()['declaration']['no_world_region']
    assert sha(SCOPE.read_bytes()) == 'b76fda84cc42826c1b4bc8dd540b60b2c3b06dce5f97159e47a171bff3cbcb06'
    scope, cont, family = read(SCOPE), read(CONT), read(FAMILY)
    assert progress(A/'CEAROI_PHYS_LOG_scratch-batch000-read-progress_v1.txt') == set(range(44))
    assert progress(A/'CEAROI_PHYS_LOG_scratch-batch000-continuation-read-progress_v1.txt') == set(range(23))
    assert family['batch000_identity_set_unchanged']
    wanted = set(family['corrected_batch000_hashes'])
    assert wanted == {r['sha256'] for r in scope['first_batch']} and len(wanted) == 106
    corrected = {}
    for group in family['corrected_families']:
        for digest in group['hashes']:
            corrected[digest] = group['family']
    records = []
    all_packets = [('original', p) for p in scope['packets'][:44]] + [('continuation', p) for p in cont['packets']]
    packet_receipts=[]
    for kind, p in all_packets:
        raw=Path(p['path']).read_bytes(); assert sha(raw)==p['sha256']
        assert len(raw.decode('utf-8'))==p['characters']
        packet_receipts.append(dict(kind=kind,**p))
    for row in scope['first_batch']:
        raw=Path(row['path']).read_bytes(); cap=Path(row['source_capture_path']).read_bytes()
        assert sha(raw)==sha(cap)==row['sha256'] and len(raw)==len(cap)==row['bytes']
        references=[dict(kind=k,index=p['index'],path=p['path'],sha256=p['sha256']) for k,p in all_packets if row['sha256'] in p['source_hashes']]
        assert references
        records.append(dict(path=row['path'],sha256=row['sha256'],bytes=row['bytes'],family=corrected[row['sha256']],
                            aliases=row['aliases'],matching_scratch_aliases=row['matching_scratch_aliases'],
                            source_capture_path=row['source_capture_path'],semantic_review='COMPLETE_SOURCE_BODY_READ',
                            source_reading='Actual full literal body; every executable/generated-code literal included. No target imports or runs.',
                            packet_references=references,evidence=str(A/'CEAROI_PHYS_LOG_scratch-batch000-source-evidence_v1.md'),
                            fresh_source_and_capture_hash_match=True,runtime_demonstrated_by_this_audit=False))
    assert len({r['family'] for r in records})==100
    result=dict(schema='exact-source-body-coverage-v1',scope_path=str(SCOPE),scope_sha256=sha(SCOPE.read_bytes()),
                family_reconciliation_path=str(FAMILY),family_reconciliation_sha256=sha(FAMILY.read_bytes()),
                continuation_index_path=str(CONT),continuation_index_sha256=sha(CONT.read_bytes()),
                identities=106,corrected_families=100,source_bytes=sum(r['bytes'] for r in records),
                original_actually_read_packets=list(range(44)),continuation_actually_read_packets=list(range(23)),
                all_targets_full_body=True,delta_targets=0,records=records,packet_receipts=packet_receipts,
                remaining_frozen_hashes_outside_this_map=988,source_only=True,target_imports=0,target_executions=0,world_cells_read=0,
                scientific_currentness_adoption_or_terrain_acceptance_inferred=False)
    p=a.out/'CEAROI_PHYS_LOG_scratch-batch000-source-coverage_v1.json'
    p.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(map_path=str(p),sha256=sha(p.read_bytes()),identities=106,families=100,source_bytes=result['source_bytes'],all_fresh_hashes_match=True,actual_reading_packets=len(all_packets),remaining_outside_map=988)))

if __name__ == '__main__': dispatch(main)
