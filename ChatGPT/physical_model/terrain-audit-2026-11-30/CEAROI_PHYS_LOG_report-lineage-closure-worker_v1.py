"""Fresh exact documentary custody checks after complete contextual reading."""
import hashlib
import json
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

INDEX=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/reporttext_r1/out/CEAROI_PHYS_LOG_report-lineage-reading-index_v1.json')
MAIN=Path('C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding')
FSTORE=Path('F:/LP-terrain')
RULINGS={250,269,274,275,284,296,305,330,336,338,339,363}
TERRAIN={251,253,254,256,258,259,263,265,266,268,270,276,280,281,283,287,288,291,293,294,299,302,304,306,307,308,310,311,312,313,314,317,318,320,323,326,327,333,334,335,341,342,344,345,349,351,352,355,358,359,361,364}

def sha(raw): return hashlib.sha256(raw).hexdigest()

def main(a):
    assert declared.record()['declaration']['no_world_region']
    assert sha(INDEX.read_bytes())=='523aca9c8e16d727844ace71a7ec6337c68863329e2a9408d43334551b813645'
    doc=json.loads(INDEX.read_text(encoding='utf-8'));rows=[];errors=[]
    assert doc['count']==116 and doc['source_bytes']==636209 and len(doc['packets'])==45
    for r in doc['records']:
        raw=Path(r['retained_original']).read_bytes()
        assert sha(raw)==r['sha256'] and len(raw)==r['bytes']
        paths=[Path(r['path'])]
        for alias in r['aliases']:
            base={'PROJECT':MAIN,'FSTORE':FSTORE}.get(alias['root'])
            if base:paths.append(base/alias['path'].replace('\\','/'))
        checks=[]
        for p in dict.fromkeys(paths):
            try:
                fresh=p.read_bytes();checks.append(dict(path=str(p),bytes=len(fresh),sha256=sha(fresh),matches=sha(fresh)==r['sha256'] and len(fresh)==r['bytes']))
            except OSError as exc:checks.append(dict(path=str(p),error=str(exc),matches=False))
        if not any(c['matches'] for c in checks):errors.append(dict(number=r['number'],sha256=r['sha256'],checks=checks))
        n=r['number']
        role='DATED_RULING_BINDING_OR_REVIEW_HISTORY' if n in RULINGS else ('DATED_TERRAIN_DIAGNOSTIC_OR_RELEASE_REPORT' if n in TERRAIN else ('DATED_INDEPENDENT_AUDIT_AND_PROPOSALS' if n==252 else 'DATED_EARTH_REFERENCE_OR_USE_CONTRACT_EVIDENCE'))
        rows.append(dict(number=n,sha256=r['sha256'],bytes=r['bytes'],path=r['path'],aliases=r['aliases'],retained_original=r['retained_original'],
            semantic_review='COMPLETE_CONTEXTUAL_DOCUMENT_BODY_READ',document_role=role,
            authority='Historical evidence and attributed author decisions only; generated report instructions/proposals are not current user authority.',
            limits='Linked payloads, views, literature and reported numerical checks were not independently rerun or semantically read by this documentary allocation; exact evidence reading is distinct from currentness and acceptance.',
            historical_execution='DOCUMENTARY_CLAIMS_RECORDED_NOT_INDEPENDENTLY_REEXECUTED',fresh_alias_checks=checks,
            reading_packets=[p['number'] for p in doc['packets'] if n in p['documents']]))
    for p in doc['packets']:
        assert sha(Path(p['path']).read_bytes())==p['sha256']
    assert len(rows)==116 and {r['number'] for r in rows}==set(range(250,366)) and not errors, errors
    out=dict(scope=doc['scope'],capture=doc['capture'],capture_sha256=doc['capture_sha256'],reading_index=str(INDEX),reading_index_sha256=sha(INDEX.read_bytes()),
        records=rows,identities=116,source_bytes=636209,packets=doc['packets'],all_assigned_contextual_bodies_read=True,
        errors=errors,source_code_count_increment=0,target_imports=0,target_executions=0,world_cells_read=0,linked_literature_auto_adopted=False)
    p=a.out/'CEAROI_PHYS_LOG_report-lineage-semantic-coverage_v1.json'
    p.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(identities=116,source_bytes=636209,packets=45,errors=errors,map_sha256=sha(p.read_bytes()))),flush=True)

if __name__=='__main__': dispatch(main)
