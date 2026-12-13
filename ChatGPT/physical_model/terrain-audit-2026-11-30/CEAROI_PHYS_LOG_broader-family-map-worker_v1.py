"""Group exact source metadata by origin, actual API/imports and consumers."""
import csv
import hashlib
import json
import re
from collections import Counter,defaultdict
from pathlib import Path,PurePosixPath
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

BASE=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120')
VERSIONS={
 '0a513aff3493d714fb1f0caa58448b8aed418f9d160a7b0c07dcbb3785dc8b9d':('numpy','2.5.3'),
 '2311ab279f112c4c98fed870068c185a9cea5cc9225142505fc55db88d6cfa43':('scipy','1.18.1'),
 '35ef3f10a64d3f848953eeb74082e59255e2c8fc035b6df02690bc8e678bf125':('cv2','5.0.0.93')}


def normalized(alias):
    root,rel=alias.split(':',1);rel=rel.replace('\\','/')
    rel=re.sub(r'^\.claude/worktrees/[^/]+/','',rel)
    return root,rel


def module_keys(alias):
    _,rel=normalized(alias)
    if not rel.endswith('.py'):return []
    path=PurePosixPath(rel);stem=path.stem
    if re.fullmatch(r'[0-9a-f]{64}',stem):return []
    keys=[]
    if stem!='__init__':keys.append(stem)
    if '/.python-packages/' in '/'+rel:
        module=rel.split('.python-packages/',1)[1][:-3].replace('/','.')
        if module.endswith('.__init__'):module=module[:-9]
        keys.append(module)
    if rel.startswith('ChatGPT/world_model/'):
        module=rel[len('ChatGPT/'):][:-3].replace('/','.')
        if module.endswith('.__init__'):module=module[:-9]
        keys.append(module)
    return keys


def location(aliases):
    normalized_aliases=[normalized(v) for v in aliases]
    dependency=[]
    for root,rel in normalized_aliases:
        if '.python-packages/' in rel:dependency.append(dict(alias_root=root,path=rel,package=rel.split('.python-packages/',1)[1].split('/')[0]))
    if dependency:
        chosen=min(dependency,key=lambda r:len(r['path']));parts=chosen['path'].split('/')
        index=parts.index('.python-packages')
        return 'DEPENDENCY_TREE_ORIGIN_EXACT_ALIAS',dependency,'/'.join(parts[:min(len(parts)-1,index+3)])
    choices=sorted(normalized_aliases,key=lambda v:('/code_store/' in v[1],'/source_snapshot/' in v[1],v[0]!='PROJECT',len(v[1])))
    root,rel=choices[0];parts=rel.split('/')
    if 'evidence' in parts:
        index=parts.index('evidence');bucket='/'.join(parts[:min(len(parts)-1,index+2)])
    elif 'scripts' in parts:
        index=parts.index('scripts');bucket='/'.join(parts[:min(len(parts)-1,index+2)])
    else:bucket='/'.join(parts[:min(len(parts)-1,3)])
    return 'PROJECT_OR_FSTORE_SOURCE_ORIGIN_ROLE_OPEN',[],root+':'+bucket


def main(a):
    assert declared.record()['declaration']['no_world_region']
    source=BASE/'broadoverlay_r2/out/CEAROI_PHYS_LOG_broader-source-reconciled_v1.jsonl'
    rows=[json.loads(line) for line in source.read_text(encoding='utf-8').splitlines()]
    shared=Path(__file__).with_name('CEAROI_PHYS_LOG_code-coverage-map_v1.csv')
    policy=json.loads(Path(__file__).with_name('CEAROI_PHYS_LOG_source-review-states_v1.json').read_text(encoding='utf-8'))
    with shared.open(encoding='utf-8-sig',newline='') as f:team=list(csv.DictReader(f))
    reviewed={r['sha256'] for r in team if r['semantic_review'] in policy['full_body_aliases']}
    for line in (BASE/'lakeclosure_r19/out/CEAROI_PHYS_LOG_lake-wrapper-source-coverage_v1.jsonl').read_text(encoding='utf-8').splitlines():
        r=json.loads(line)
        if r['state']=='DIRECT_BODY_REVIEW':reviewed.add(r['sha256'])
    reviewed.update(VERSIONS)
    by_sha={r['sha256']:r for r in rows};modules=defaultdict(set);families=defaultdict(list)
    for r in rows:
        for alias in r['aliases']:
            for module in module_keys(alias):modules[module].add(r['sha256'])
        origin,deps,bucket=location(r['aliases']);r.update(origin_evidence=origin,dependency_origin_aliases=deps,directory_bucket=bucket)
        r['current_exact_body_reviewed']=r['sha256'] in reviewed
        r['actual_role']='FROZEN_DEPENDENCY_VERSION_METADATA_BODY_READ' if r['sha256'] in VERSIONS else 'NOT_ESTABLISHED_BY_THIS_MAP'
        signature=dict(directory=bucket,imports=r.get('imports',[]),function_names=sorted({f['name'] for f in r.get('functions',[])}))
        sig=hashlib.sha256(json.dumps(signature,sort_keys=True).encode('utf-8')).hexdigest();r['api_import_family_sha256']=sig
        families[sig].append(r['sha256'])
    importers=defaultdict(list);edges=[]
    for r in rows:
        for module in r.get('imports',[]):
            candidates=sorted(modules.get(module,[]))
            if not candidates:continue
            edge=dict(importer_sha256=r['sha256'],importer_path=r.get('path',r['aliases'][0]),imported_module=module,candidate_source_sha256=candidates,
                resolution='UNIQUE_SOURCE_CANDIDATE_NOT_RUNTIME_PROOF' if len(candidates)==1 else 'AMBIGUOUS_SOURCE_CANDIDATES_NOT_RUNTIME_PROOF',
                importer_body_reviewed=r['sha256'] in reviewed)
            edges.append(edge)
            for h in candidates:
                if r['sha256'] in reviewed:importers[h].append(dict(sha256=r['sha256'],path=edge['importer_path'],module=module,resolution=edge['resolution']))
    for r in rows:
        r['reviewed_source_importer_candidates']=importers[r['sha256']]
        r['scientific_role_from_imports']='UNPROVEN';r['execution_from_source_or_imports']='NOT_ESTABLISHED'
    family_rows=[]
    for sig,members in families.items():
        first=by_sha[members[0]]
        family_rows.append(dict(api_import_family_sha256=sig,directory_bucket=first['directory_bucket'],imports=first.get('imports',[]),
            function_names=sorted({f['name'] for f in first.get('functions',[])}),members=members,
            exact_ast_groups=len({by_sha[h].get('ast_sha256',h) for h in members}),typed_literal_ast_groups=len({by_sha[h].get('typed_literal_ast_sha256',h) for h in members}),
            body_reviewed=sum(h in reviewed for h in members),unknown_body=sum(h not in reviewed for h in members),
            known_reviewed_import_consumers=sum(bool(importers[h]) for h in members),
            qualification='Same recorded source API/import interface and directory only. Actual operators/literal deltas remain distinct. This is a review assignment family, not semantic equivalence or role closure.'))
    directory_rows=[]
    for bucket in sorted({r['directory_bucket'] for r in rows}):
        selected=[r for r in rows if r['directory_bucket']==bucket]
        directory_rows.append(dict(directory_bucket=bucket,identities=len(selected),body_reviewed=sum(r['current_exact_body_reviewed'] for r in selected),
            unknown_body=sum(not r['current_exact_body_reviewed'] for r in selected),dependency_tree_origin=sum(bool(r['dependency_origin_aliases']) for r in selected),
            numeric_import_potential_not_role=sum(bool(r.get('numeric_import_facets')) for r in selected),dynamic_calls=sum(bool(r.get('dynamic_calls')) for r in selected),
            referenced_by_reviewed_import_candidate=sum(bool(importers[r['sha256']]) for r in selected),
            example_sources=[dict(sha256=r['sha256'],path=r.get('path'),imports=r.get('imports',[]),actual_role=r['actual_role']) for r in selected[:3]]))
    for name,records in (('broader-source-role-inventory',rows),('broader-api-import-families',family_rows),('broader-import-candidate-edges',edges),('broader-directory-role-inventory',directory_rows)):
        with (a.out/('CEAROI_PHYS_LOG_'+name+'_v1.jsonl')).open('w',encoding='utf-8') as f:
            for r in records:f.write(json.dumps(r,ensure_ascii=False)+'\n')
    manual=[]
    for h,(package,version) in VERSIONS.items():
        r=by_sha[h];manual.append(dict(path=r['path'],sha256=h,semantic_review='COMPLETE_SOURCE_BODY_READ',coverage_basis='Complete frozen version module body read. Explicit version strings and release flags only; no module was imported. Current installed version not established.',actual_role='FROZEN_DEPENDENCY_VERSION_METADATA',package=package,version=version))
    (a.out/'CEAROI_PHYS_LOG_broader-version-body-coverage_v1.json').write_text(json.dumps(manual,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    outside=[r for r in rows if r['reading_scope']=='OUTSIDE_NAMED_LAKE_AND_HINT' and not r['current_exact_body_reviewed']]
    result=dict(source=str(source),shared_map_sha256=hashlib.sha256(shared.read_bytes()).hexdigest(),all_identities=len(rows),api_import_families=len(families),directory_buckets=len(directory_rows),
        outside_unknown_identities=len(outside),outside_unknown_dependency_origins=dict(Counter(d['package'] for r in outside for d in r['dependency_origin_aliases'][:1])),
        outside_unknown_without_dependency_origin=sum(not r['dependency_origin_aliases'] for r in outside),
        outside_unknown_imported_by_reviewed_source_candidate=sum(bool(importers[r['sha256']]) for r in outside),
        installed_distribution_currentness='UNESTABLISHED; origin aliases are frozen inventory evidence only',
        scientific_roles='Unproved except explicitly read bodies; no directory, API or import-only role classification',world_cells_read=0,target_imports=0,target_executions=0)
    (a.out/'CEAROI_PHYS_LOG_broader-family-map-summary_v1.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result),flush=True)


if __name__=='__main__':dispatch(main)
