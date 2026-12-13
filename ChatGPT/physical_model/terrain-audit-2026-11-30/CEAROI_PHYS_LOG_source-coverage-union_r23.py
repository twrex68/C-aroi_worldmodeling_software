"""Documentation-only exact coverage union and fresh source identity validation."""
import csv,hashlib,json,re
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch
A=Path('C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/.claude/worktrees/obligations-registry/ChatGPT/physical_model/terrain-audit-2026-11-30')
SHARED=A/'CEAROI_PHYS_LOG_code-coverage-map_v1.csv'
MAPS=[(A/'CEAROI_PHYS_LOG_actual164-source-coverage_v1.json','CEAROI_PHYS_LOG_actual164-source-evidence_v1.md'),(A/'CEAROI_PHYS_LOG_syntax-body-coverage_v1.json','CEAROI_PHYS_LOG_syntax-body-evidence_v1.md'),(Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/physicalhelpers_r2/out/CEAROI_PHYS_LOG_physical-helper-coverage_v1.json'),'CEAROI_PHYS_LOG_physical-helper-extension-evidence_v1.md')]
ACCEPTED={'COMPLETE_SOURCE_BODY_READ','COMPLETE_SOURCE_BODY_OR_ALL_LITERAL_DELTAS_READ','COMPLETE_LITERAL_BASELINE_AND_ALL_DELTAS_READ'}
def main(a):
    assert declared.record()['declaration']['no_world_region']
    with SHARED.open(encoding='utf-8-sig',newline='') as f:r=csv.DictReader(f);fields=r.fieldnames;rows=list(r)
    before=len(rows);known={r['sha256']:r for r in rows};merges=[]
    for map_path,evidence in MAPS:
        doc=json.loads(map_path.read_text(encoding='utf-8-sig'));records=doc if isinstance(doc,list) else doc['records'];added=0;prior=0
        for r in records:
            state=r.get('semantic_review',r.get('state'));assert state in ACCEPTED,(r['path'],state)
            p=Path(r['path']);sha=hashlib.sha256(p.read_bytes()).hexdigest();assert sha==r['sha256'],str(p)
            if sha in known:prior+=1;continue
            row={k:'' for k in fields};row.update(family=r.get('family',re.sub(r'_v\d+$','',p.stem)),path=str(p).replace('\\','/'),sha256=sha,semantic_review=state,coverage_basis=evidence+'; exact source body or complete baseline/all literal deltas; no execution inference',execution_identity_status='NOT_INFERRED_FROM_SOURCE_USE_EXACT_RECEIPT')
            rows.append(row);known[sha]=row;added+=1
        merges.append(dict(map=str(map_path),map_sha256=hashlib.sha256(map_path.read_bytes()).hexdigest(),paths=len(records),unique_hashes=len({r['sha256'] for r in records}),fresh_rehash_matches=len(records),added_hashes=added,already_present_or_alias=prior,evidence=evidence))
    dest=a.out/SHARED.name
    with dest.open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(sorted(rows,key=lambda r:(r['path'],r['sha256'])))
    proof=dict(before=before,after=len(rows),unique_hashes=len({r['sha256'] for r in rows}),shared_before_sha256=hashlib.sha256(SHARED.read_bytes()).hexdigest(),shared_after_sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),merges=merges,targets_executed=False)
    (a.out/'CEAROI_PHYS_LOG_source-coverage-union_r23.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(proof))
if __name__=='__main__':dispatch(main)
