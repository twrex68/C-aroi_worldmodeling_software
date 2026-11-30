"""Record full manual source review with fresh exact hash custody. No target imports."""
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
    packet=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/testscapture_r1/out')
    roster_path=BASE/'testssplit_r1/out/CEAROI_PHYS_LOG_world-tests-lineage-retained-roster_v1.json'
    roster=json.loads(roster_path.read_text(encoding='utf-8'))
    index=json.loads((packet/'CEAROI_PHYS_LOG_world-tests-source-reading-index_v1.json').read_text(encoding='utf-8'))
    frozen=json.loads((Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/testsscope_r2/out/CEAROI_PHYS_LOG_world-tests-source-scope_v1.json')).read_text(encoding='utf-8'))
    known={r['sha256'] for r in frozen['all_selected'] if r['exact_body_reviewed']}
    owned={r['sha256'] for r in roster['identities']}
    assert len(owned)==43
    blocks=[]
    for n in range(18):
        path=packet/('CEAROI_PHYS_LOG_world-tests-source-reading-%03d_v1.txt'%n)
        raw=path.read_bytes()
        text=raw.decode('utf-8')
        read=text if n<17 else text.split('FAMILY test_obligations_gate.py')[0]
        blocks.append(dict(block=n,path=str(path),sha256=hashlib.sha256(raw).hexdigest(),read_text_sha256=hashlib.sha256(read.encode('utf-8')).hexdigest(),read_characters=len(read),state='COMPLETE_PACKET_READ' if n<17 else 'PREFIX_READ_THROUGH_END_OF_TEST_NORTH_WATERWAY_BEFORE_RESERVED_FAMILY'))
    rows=[];errors=[]
    for r in roster['identities']:
        path=Path(r['path']);actual=hashlib.sha256(path.read_bytes()).hexdigest()
        if actual!=r['sha256']:errors.append(dict(path=str(path),expected=r['sha256'],actual=actual))
        baseline=r['baseline_sha256']
        assert baseline is None or baseline in owned or baseline in known,baseline
        use=[n for n,hashes in enumerate(index['block_sources']) if r['sha256'] in hashes]
        assert use and max(use)<=17
        rows.append(dict(sha256=r['sha256'],path=str(path),aliases=r['original']['aliases'],bytes=r['bytes'],family=r['family'],baseline_sha256=baseline,
            semantic_review='COMPLETE_SOURCE_BODY_READ' if r['mode']=='FULL_BASELINE' else 'COMPLETE_LITERAL_BASELINE_AND_ALL_DELTAS_READ',
            reading_method=r['mode'],reading_blocks=use,embedded_payloads_read=True,frozen_hash_matches=actual==r['sha256'],
            evidence='CEAROI_PHYS_LOG_world-tests-lineage-source-evidence_v1.md',currentness='SOURCE_REVIEW_ONLY_NO_EXECUTION_OR_ADOPTION_INFERRED'))
    recovered=BASE/'frozenrecover_r6/out/CEAROI_PHYS_LOG_frozen-epoch-tests_v1.py'
    receipt_path=BASE/'frozenrecover_r6/out/CEAROI_PHYS_LOG_frozen-source-recovery_v1.json'
    receipt=json.loads(receipt_path.read_text(encoding='utf-8'))
    expected='0ea3aa72c6d443bbf70d9db9898ca64cc3f8971fb510e5b47596a4ebe8aae446'
    original=next(r for r in receipt['records'] if r['expected_sha256']==expected)
    raw=recovered.read_bytes()
    assert original['matched'] is True and original['actual_sha256']==expected
    assert hashlib.sha256(raw).hexdigest()==expected and len(raw)==original['bytes']
    assert any(r['sha256']==expected for r in frozen['all_selected'])
    frozen_recovered=next(r for r in frozen['all_selected'] if r['sha256']==expected)
    rows.append(dict(sha256=expected,path=str(recovered),aliases=frozen_recovered['aliases'],original_path=original['original_path'],bytes=len(raw),family='test_registry_epoch.py',
        baseline_sha256=None,semantic_review='COMPLETE_SOURCE_BODY_READ',reading_method='FULL_AUTHENTIC_RECOVERED_GIT_BLOB',
        reading_blocks=[],embedded_payloads_read=True,frozen_hash_matches=True,evidence='CEAROI_PHYS_LOG_world-tests-lineage-source-evidence_v1.md',
        recovery=dict(receipt=str(receipt_path),receipt_sha256=hashlib.sha256(receipt_path.read_bytes()).hexdigest(),origin_commit=original['origin_commit'],
            origin_git_path=original['origin_git_path'],matched_checkout_representation=original['matched_checkout_representation']),
        currentness='HISTORICAL_FROZEN_SOURCE_ONLY_CURRENT_CHANGED_TEST_NOT_SUBSTITUTED'))
    assert not errors,errors
    result=dict(scope='FROZEN_WORLD_MODEL_TEST_LINEAGE_43_PLUS_ONE_AUTHENTIC_RECOVERY',global_test_aliases=117,global_prior_full_bodies=31,global_available_new=85,conversation_reserved=42,
        identities=rows,identity_count=len(rows),families=len({r['family'] for r in rows}),source_bytes=sum(r['bytes'] for r in rows),methods=dict(Counter(r['semantic_review'] for r in rows)),
        manual_reading_complete=True,blocks=blocks,roster=dict(path=str(roster_path),sha256=hashlib.sha256(roster_path.read_bytes()).hexdigest()),source_hash_errors=errors,
        transitive_body_scope_expanded=False,target_imports=0,target_executions=0,world_cells_read=0)
    dest=audit/'CEAROI_PHYS_LOG_world-tests-lineage-source-coverage_v1.json'
    text=json.dumps(result,ensure_ascii=False,indent=2)+'\n'
    dest.write_text(text,encoding='utf-8');(a.out/dest.name).write_text(text,encoding='utf-8')
    print(json.dumps({k:result[k] for k in ('identity_count','families','source_bytes','methods','source_hash_errors')}),flush=True)

if __name__=='__main__':dispatch(main)
