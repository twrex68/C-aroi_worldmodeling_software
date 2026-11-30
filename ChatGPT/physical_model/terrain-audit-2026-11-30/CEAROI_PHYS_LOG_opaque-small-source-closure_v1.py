"""Bind30 actual whole-body readings without importing or executing targets."""
import csv
import hashlib
import json
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main(a):
    assert declared.record()['declaration']['no_world_region']
    audit=Path(__file__).parent
    scope=audit/'CEAROI_PHYS_LOG_opaque-small-source-scope_v1.json'
    note=audit/'CEAROI_PHYS_LOG_opaque-small-source-evidence_v1.md'
    doc=json.loads(scope.read_text(encoding='utf-8'))
    text=note.read_text(encoding='utf-8')
    assert '\u2014' not in text and len(doc['records'])==30
    with (audit/'CEAROI_PHYS_LOG_code-coverage-map_v1.csv').open(encoding='utf-8-sig',newline='') as f:
        known={r['sha256'] for r in csv.DictReader(f)}
    records=[]
    for r in doc['records']:
        assert not r['meaningful_name_candidates'] and r['sha256'] not in known
        p=next(Path(c['path']) for c in r['alias_availability'] if c['status']=='AVAILABLE_STAT_ONLY')
        raw=p.read_bytes()
        assert len(raw)==r['bytes'] and hashlib.sha256(raw).hexdigest()==r['sha256']
        assert r['sha256'][:8] in text
        target=a.out/('CEAROI_PHYS_LOG_opaque-original-'+r['sha256']+'_v1.txt')
        target.write_bytes(raw)
        records.append(dict(sha256=r['sha256'],path=str(p),bytes=len(raw),aliases=r['aliases'],
            retained_original=str(target),state='COMPLETE_LITERAL_BODY_READ',evidence=note.name,
            target_execution='NOT_RUN_BY_AUDIT',physical_acceptance='NOT_INFERRED'))
    assert sum(r['bytes'] for r in records)==28369
    result=dict(records=records,identities=30,source_bytes=28369,scope_sha256=sha(scope),evidence_sha256=sha(note),
        semantic_basis='Root read all30 complete literal bodies in three bounded10-body displays, no deltas/templates.',
        target_imports=0,target_executions=0,world_cells_read=0,all_project_source_complete=False)
    (a.out/'CEAROI_PHYS_LOG_opaque-small-source-coverage_v1.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(identities=30,source_bytes=28369)))


if __name__=='__main__':
    dispatch(main)
