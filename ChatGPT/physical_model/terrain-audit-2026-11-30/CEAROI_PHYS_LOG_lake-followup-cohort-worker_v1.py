"""Freeze actual-body review cohorts from corrected complete lake debt."""
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

BASE=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120')
NUMERIC={'numpy','scipy','numba','rasterio','osgeo','landlab','sympy'}


def main(a):
    assert declared.record()['declaration']['no_world_region']
    source=BASE/'lakeclosure_r19/out/CEAROI_PHYS_LOG_lake-wrapper-residual_v1.json'
    doc=json.loads(source.read_text(encoding='utf-8'));pending=doc['residual']
    catalog=[json.loads(line) for line in (BASE/'lakewrappers_r1/out/CEAROI_PHYS_LOG_lake-wrapper-catalog_v1.jsonl').read_text(encoding='utf-8').splitlines()]
    by_hash={r['sha256']:r for r in catalog}
    owned=json.loads((BASE/'lakecohorts_r1/out/CEAROI_PHYS_LOG_lake-cohort_lineage_metadata_v2.json').read_text(encoding='utf-8'))
    owned_hashes={r['sha256'] for r in owned};groups={}
    for r in pending:
        facts=by_hash[r['sha256']];row=dict(r,imports=facts['imports'],calls=facts['calls'],source_bytes=facts['bytes'],
            numeric_import_facets=[x for x in facts['imports'] if x.split('.')[0] in NUMERIC],
            dynamic_call_facets=facts['dynamic_code_calls'],actual_body_review='PENDING',
            assignment_is_not_semantic_role_proof=True)
        family=re.sub(r'_v\d+$','',Path(r['path']).stem);groups.setdefault(family,[]).append(row)
    cohorts={k:[] for k in ('process_followup','root_followup','lineage_metadata_active','unassigned')};used=set()
    for k,v in groups.items():
        if any(r['sha256'] in owned_hashes for r in v):cohorts['lineage_metadata_active'].extend(v);used.add(k)
    for k,v in sorted(groups.items()):
        if k in used:continue
        transform=any('ast' in r['imports'] or any(x in ('ast.parse','re.subn','re.sub','importlib.import_module','exec','eval','compile') for x in r['calls']) for r in v)
        if transform and len(cohorts['process_followup'])<100:cohorts['process_followup'].extend(v);used.add(k)
    ranked=sorted(((k,v) for k,v in groups.items() if k not in used),key=lambda kv:(not any(r['numeric_import_facets'] for r in kv[1]),-sum(len(r['calls']) for r in kv[1]),kv[0]))
    for k,v in ranked:
        if len(cohorts['root_followup'])<50:cohorts['root_followup'].extend(v);used.add(k)
        elif len(cohorts['process_followup'])<100:cohorts['process_followup'].extend(v);used.add(k)
    for k,v in groups.items():
        if k not in used:cohorts['unassigned'].extend(v)
    assert sum(map(len,cohorts.values()))==len(pending)
    assigned=[r['path'] for rows in cohorts.values() for r in rows];assert len(assigned)==len(set(assigned))
    for k,v in cohorts.items():
        for r in v:r['assigned_to']=k
        (a.out/('CEAROI_PHYS_LOG_lake-cohort_'+k+'_v3.json')).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    result=dict(source=str(source),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),source_team_cutoff=doc['summary']['team_map'],
        semantic_debt_paths=len(pending),unique_source_hashes=len({r['sha256'] for r in pending}),cohorts={k:len(v) for k,v in cohorts.items()},
        debt_states=dict(Counter(r['state'] for r in pending)),
        basis='Version stem groups are ownership only. Priority uses actual imports/call syntax to surface scientific/source-transform potential, never to assert role or exclude pure Python algorithms. Allowed-call role-unproven identities remain in debt.',
        world_cells_read=0,target_imports=0,target_executions=0)
    (a.out/'CEAROI_PHYS_LOG_lake-followup-summary_v1.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result),flush=True)


if __name__=='__main__':dispatch(main)
