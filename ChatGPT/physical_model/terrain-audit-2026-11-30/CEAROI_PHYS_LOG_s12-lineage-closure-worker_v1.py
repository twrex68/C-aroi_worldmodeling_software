"""Publish exact evidence after manual complete source packet reading."""
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

BASE=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120')

def main(a):
    assert declared.record()['declaration']['no_world_region']
    audit=Path(__file__).parent
    packet=BASE/'patchersplit_r1/out'
    roster_path=packet/'CEAROI_PHYS_LOG_s12-data_lineage-roster_v1.json'
    roster=json.loads(roster_path.read_text(encoding='utf-8'))
    policy=json.loads((audit/'CEAROI_PHYS_LOG_source-review-states_v1.json').read_text(encoding='utf-8'))
    shared_path=audit/'CEAROI_PHYS_LOG_code-coverage-map_v1.csv'
    with shared_path.open(encoding='utf-8-sig',newline='') as f:shared=list(csv.DictReader(f))
    reviewed={r['sha256'] for r in shared if r['semantic_review'] in policy['full_body_aliases']}
    owned={r['sha256'] for r in roster['identities']}
    all_scope=json.loads(Path(roster['frozen_scope']).read_text(encoding='utf-8'))
    pending={r['sha256'] for r in all_scope['pending']}
    blocks=[]
    assert roster['reading_blocks']==48 and len(owned)==147
    for n in range(48):
        path=packet/('CEAROI_PHYS_LOG_s12-data_lineage-reading-%03d_v1.txt'%n)
        blocks.append(dict(block=n,path=str(path),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),state='ACTUALLY_READ_COMPLETE_SOURCE_AND_EMBEDDED_PAYLOAD'))
    rows=[];errors=[]
    for r in roster['identities']:
        path=Path(r['path']);actual=hashlib.sha256(path.read_bytes()).hexdigest()
        if actual!=r['sha256']:errors.append(dict(path=str(path),expected=r['sha256'],actual=actual))
        baseline=r['baseline_sha256']
        assert baseline is None or baseline in owned or baseline in reviewed,baseline
        use=[n for n,ss in enumerate(roster['block_sources']) if r['sha256'] in ss]
        assert use
        rows.append(dict(sha256=r['sha256'],path=str(path),bytes=r['bytes'],family=r['family'],baseline_sha256=baseline,
            semantic_review='COMPLETE_SOURCE_BODY_READ' if r['mode']=='FULL_BASELINE' else 'COMPLETE_LITERAL_BASELINE_AND_ALL_DELTAS_READ',
            reading_method=r['mode'],reading_blocks=use,embedded_payloads_read=True,source_role='ACTUAL_BODY_REVIEWED_PATCHER_WRAPPER_DIAGNOSTIC_OR_EMBEDDED_OPERATOR',
            frozen_hash_matches=actual==r['sha256'],already_shared_after_freeze=r['sha256'] in reviewed,
            evidence='CEAROI_PHYS_LOG_s12-lineage-source-evidence_v1.md',currentness='SOURCE_REVIEW_ONLY_NO_EXECUTION_OR_ADOPTION_INFERRED'))
    assert not errors,errors
    result=dict(scope='FROZEN_S12_PATCHER_LINEAGE_ALLOCATION_ONLY',global_total=639,global_prior=222,global_new=417,
        identities=rows,identity_count=len(rows),families=len(roster['families']),source_bytes=sum(r['bytes'] for r in rows),
        methods=dict(Counter(r['semantic_review'] for r in rows)),all_48_blocks_read=True,blocks=blocks,
        roster=dict(path=str(roster_path),sha256=hashlib.sha256(roster_path.read_bytes()).hexdigest()),
        shared_cutoff=dict(path=str(shared_path),rows=len(shared),sha256=hashlib.sha256(shared_path.read_bytes()).hexdigest()),
        already_shared_own_hashes=sorted(owned&reviewed),already_shared_global_frozen_new_hashes=sorted(pending&reviewed),
        source_hash_errors=errors,transitive_body_scope_expanded=False,target_imports=0,target_executions=0,world_cells_read=0)
    dest=audit/'CEAROI_PHYS_LOG_s12-lineage-source-coverage_v1.json'
    text=json.dumps(result,ensure_ascii=False,indent=2)+'\n'
    dest.write_text(text,encoding='utf-8');(a.out/dest.name).write_text(text,encoding='utf-8')
    print(json.dumps({k:result[k] for k in ('identity_count','families','source_bytes','methods','already_shared_own_hashes','already_shared_global_frozen_new_hashes','source_hash_errors')}),flush=True)

if __name__=='__main__':dispatch(main)
