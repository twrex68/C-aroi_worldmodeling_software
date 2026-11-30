"""Reconcile the frozen 301 import-linked identities; metadata scope only."""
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
    source=BASE/'broadfamilies_r1/out/CEAROI_PHYS_LOG_broader-source-role-inventory_v1.jsonl'
    rows=[json.loads(v) for v in source.read_text(encoding='utf-8').splitlines()]
    policy=json.loads((audit/'CEAROI_PHYS_LOG_source-review-states_v1.json').read_text(encoding='utf-8'))
    shared=audit/'CEAROI_PHYS_LOG_code-coverage-map_v1.csv'
    with shared.open(encoding='utf-8-sig',newline='') as f:
        reviewed={r['sha256'] for r in csv.DictReader(f) if r['semantic_review'] in policy['full_body_aliases']}
    lake=BASE/'lakeclosure_r22/out/CEAROI_PHYS_LOG_lake-wrapper-source-coverage_v1.jsonl'
    reviewed.update(r['sha256'] for r in map(json.loads,lake.read_text(encoding='utf-8').splitlines()) if r['state']=='DIRECT_BODY_REVIEW')
    frozen=[r for r in rows if r['reading_scope']=='OUTSIDE_NAMED_LAKE_AND_HINT' and not r['current_exact_body_reviewed'] and r['reviewed_source_importer_candidates']]
    # The field is pinned by the family map. Do not silently alter this cohort.
    if not frozen:
        scopes=Counter(r.get('reading_scope') for r in rows)
        raise ValueError('Frozen cohort empty: '+repr(scopes))
    result=[]
    for r in frozen:
        deps=r['dependency_origin_aliases']
        packages=sorted({d['package'] for d in deps})
        consumers=r['reviewed_source_importer_candidates']
        result.append(dict(sha256=r['sha256'],path=r.get('path'),bytes=r.get('bytes'),
            aliases=r['aliases'],dependency_origin_packages=packages,dependency_origin_aliases=deps,
            current_exact_body_reviewed=r['sha256'] in reviewed,directory_bucket=r['directory_bucket'],
            imports=r.get('imports',[]),functions=[f['name'] for f in r.get('functions',[])],
            dynamic_calls=r.get('dynamic_calls',[]),consumer_candidates=consumers,
            symbolic_modules=sorted({c['module'] for c in consumers}),
            role='UNESTABLISHED_BY_IMPORT_METADATA',execution='NOT_ESTABLISHED',
            current_installation='NOT_ESTABLISHED',world_cells_read=0))
    summary=dict(frozen_import_linked_identities=len(result),now_exact_body_reviewed=sum(r['current_exact_body_reviewed'] for r in result),
        remaining=sum(not r['current_exact_body_reviewed'] for r in result),
        frozen_origin_split=dict(Counter('+'.join(r['dependency_origin_packages']) or 'NO_DEPENDENCY_TREE_ALIAS' for r in result)),
        remaining_origin_split=dict(Counter('+'.join(r['dependency_origin_packages']) or 'NO_DEPENDENCY_TREE_ALIAS' for r in result if not r['current_exact_body_reviewed'])),
        remaining_directories=dict(Counter(r['directory_bucket'] for r in result if not r['current_exact_body_reviewed'])),
        metadata_only=True,semantic_promotions=0,world_cells_read=0,target_imports=0,
        input_identities=[dict(path=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in (source,shared,lake)])
    (a.out/'CEAROI_PHYS_LOG_import-linked-scope_v1.json').write_text(json.dumps(dict(summary=summary,identities=result),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    compact=[dict(sha256=r['sha256'],path=r['path'],packages=r['dependency_origin_packages'],modules=r['symbolic_modules'],
        functions=r['functions'],consumers=[c['path'] for c in r['consumer_candidates']],closed=r['current_exact_body_reviewed']) for r in result if not r['dependency_origin_packages']]
    (a.out/'CEAROI_PHYS_LOG_import-linked-project-candidates_v1.json').write_text(json.dumps(compact,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    lines=[]
    for r in result:
        unique=[c for c in r['consumer_candidates'] if c['resolution'].startswith('UNIQUE')]
        lines.append('\t'.join((r['sha256'],str(r['path']),','.join(r['symbolic_modules']),str(len(unique)),str(len(r['consumer_candidates'])),','.join(r['functions'][:12]))))
    (a.out/'CEAROI_PHYS_LOG_import-linked-compact_v1.tsv').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    summary['identities_with_unique_source_candidate_consumer']=sum(any(c['resolution'].startswith('UNIQUE') for c in r['consumer_candidates']) for r in result)
    summary['identities_only_ambiguous_consumers']=sum(not any(c['resolution'].startswith('UNIQUE') for c in r['consumer_candidates']) for r in result)
    summary['symbolic_module_identity_counts']=dict(Counter(m for r in result for m in r['symbolic_modules']))
    summary['dependency_packages_unique_candidate_counts']=dict(Counter('+'.join(r['dependency_origin_packages']) or 'NO_DEPENDENCY_TREE_ALIAS' for r in result if any(c['resolution'].startswith('UNIQUE') for c in r['consumer_candidates'])))
    proposed_modules={'cearoi_districts_loader_v2','c1_rough_provinces_v1','c1_rough_regions_v1','c1_rough_regions_v2','cearoi_sheet_geom_v1','cearoi_route_v1','cearoi_route_v2','c1_greenhouse_tunes_v1'}
    proposed=[r for r in result if set(r['symbolic_modules']) & proposed_modules]
    (a.out/'CEAROI_PHYS_LOG_import-linked-proposed-next-scope_v1.json').write_text(json.dumps(dict(
        status='PROPOSED_SOURCE_REVIEW_SCOPE_ONLY_NOT_ASSIGNED_OR_READ',identities=proposed,
        rationale='Eight project model helper identities with specific producer imports and physical boundary, roughness, geometry, routing or thermal interfaces. API/import evidence establishes a review priority, not unreviewed operator semantics or present adoption.'),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (a.out/'CEAROI_PHYS_LOG_import-linked-summary_v1.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(summary),flush=True)


if __name__=='__main__':dispatch(main)
