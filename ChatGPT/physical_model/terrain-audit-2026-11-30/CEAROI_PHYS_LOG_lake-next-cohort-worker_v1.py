"""Freeze disjoint source-review allocations and exact broader identity debt."""
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

BASE=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120')
STATE_PATH=Path(__file__).with_name('CEAROI_PHYS_LOG_source-review-states_v1.json')
STATE_POLICY=json.loads(STATE_PATH.read_text(encoding='utf-8'))
FULL=set(STATE_POLICY['full_body_aliases'])


def read_json(path):return json.loads(path.read_text(encoding='utf-8-sig'))


def main(a):
    assert declared.record()['declaration']['no_world_region']
    shared=Path(__file__).with_name('CEAROI_PHYS_LOG_code-coverage-map_v1.csv')
    raw=shared.read_bytes()
    with shared.open(encoding='utf-8-sig',newline='') as f:team=list(csv.DictReader(f))
    reviewed={r['sha256'] for r in team if r['semantic_review'] in FULL}
    local=BASE/'lakeclosure_r16/out/CEAROI_PHYS_LOG_lake-wrapper-source-coverage_v1.jsonl'
    lake=[json.loads(s) for s in local.read_text(encoding='utf-8').splitlines()]
    local_closed={r['sha256'] for r in lake if r['state'] in {'DIRECT_BODY_REVIEW','TEAM_EXACT_SOURCE_BODY_REVIEW_IN_SHARED_MAP','EXACT_TYPED_LITERAL_TEMPLATE_BODY_REVIEW','THIN_BOUNDED_DISPATCH_BODY_CLASSIFIED_BY_EXPLICIT_AST_GRAMMAR'}}
    old=BASE/'lakeroles_r2/out'
    eligible={r['sha256']:r for k in ('remaining','metadata_candidates') for r in read_json(old/('CEAROI_PHYS_LOG_lake-cohort_'+k+'_v1.json'))}
    pending=[r for h,r in eligible.items() if h not in reviewed|local_closed]
    groups={}
    for r in pending:groups.setdefault(re.sub(r'_v\d+$','',Path(r['path']).stem),[]).append(r)
    cohorts={k:[] for k in ('conversation_next','root_next','process_next','active_process_dependencies','lineage_metadata','unassigned')}
    used=set()
    active={'inspect_carrand_source_support','verify_carrand_context_land','adopt_saral_feature_cuts','build_carrand_lone_context',
        'build_carrand_enclosed_holes','build_carrand_estuary_review','survey_carrand_relief','prepare_carrand_region143_noise'}
    for k,v in groups.items():
        if k in active:cohorts['active_process_dependencies'].extend(v);used.add(k)
    # Exact known unresolved imports go to one worker with all version siblings.
    for name in ('inspect_carrand_context_lake_gap','register_carrand_break_islands','saral_source_design'):
        if name in groups:cohorts['conversation_next'].extend(groups[name]);used.add(name)
    numeric=[(k,v) for k,v in sorted(groups.items()) if k not in used and any(r.get('numeric_library_imports') for r in v)]
    for k,v in numeric:
        key='conversation_next' if len(cohorts['conversation_next'])<100 else 'root_next' if len(cohorts['root_next'])<40 else None
        if key:cohorts[key].extend(v);used.add(k)
    # Imported AST/regex source mutation remains actual-body work, never profile proof.
    for k,v in sorted(groups.items()):
        if k in used:continue
        source_mutation=any('ast' in r.get('imports',[]) or any(x['call'] in ('ast.parse','re.subn','re.sub') for x in r.get('calls',[])) for r in v)
        if source_mutation and len(cohorts['process_next'])<100:cohorts['process_next'].extend(v);used.add(k)
    for k,v in sorted(groups.items()):
        if k in used:continue
        key='lineage_metadata' if all(r['facet']=='DELEGATED_OR_METADATA_BODY_PENDING' for r in v) else 'unassigned'
        cohorts[key].extend(v)
    assert sum(map(len,cohorts.values()))==len(pending)
    for k,v in cohorts.items():
        for r in v:r.update(assignment=k,reading_state='PENDING_ACTUAL_BODY_REVIEW',assignment_basis='Disjoint exact identity/family ownership only; AST facets do not establish semantics or execution')
        (a.out/('CEAROI_PHYS_LOG_lake-cohort_'+k+'_v2.json')).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    inv=BASE/'combined_r1/out'
    hints_path=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au121/code_r2/out/CEAROI_PHYS_LOG_hint-identity-map_v1.csv')
    with hints_path.open(encoding='utf-8-sig',newline='') as f:hints={r['sha256'] for r in csv.DictReader(f)}
    lake_hashes={r['sha256'] for r in lake}
    direct_hashes={r['sha256'] for r in lake if r['state']=='DIRECT_BODY_REVIEW'}
    role_hashes={r['sha256'] for r in lake if r['state'] in {'THIN_BOUNDED_DISPATCH_BODY_CLASSIFIED_BY_EXPLICIT_AST_GRAMMAR','EXACT_TYPED_LITERAL_TEMPLATE_BODY_REVIEW'}}
    rows=[]
    with (inv/'CEAROI_PHYS_LOG_code-inventory_v1.jsonl').open(encoding='utf-8') as f:
        for line in f:
            r=json.loads(line);h=r['sha256'];facts=r.get('facts',{})
            in_lake=h in lake_hashes;in_hint=h in hints
            state='ACTUAL_BODY_REVIEWED_EXACT_HASH' if h in reviewed or h in direct_hashes else 'EXPLICIT_ROLE_OR_TEMPLATE_PROOF_ONLY' if h in role_hashes else 'SEMANTIC_REVIEW_NOT_ESTABLISHED'
            rows.append(dict(sha256=h,path=r['representative_root']+':'+r['representative_path'],in_named_lake=in_lake,in_hint_roster=in_hint,state=state,
                location_scope='NAMED_LAKE_OR_HINT' if in_lake or in_hint else 'OUTSIDE_NAMED_LAKE_AND_HINT',
                imports=facts.get('imports',[]),functions=len(facts.get('functions',[])),parse_status=facts.get('parse_status'),
                static_facts_not_semantic=True,execution='NOT_INFERRED'))
    with (a.out/'CEAROI_PHYS_LOG_broader-source-debt_v1.jsonl').open('w',encoding='utf-8') as f:
        for r in rows:f.write(json.dumps(r,ensure_ascii=False)+'\n')
    summary=dict(shared_map=dict(path=str(shared),sha256=hashlib.sha256(raw).hexdigest(),rows=len(team),fully_read_unique_hashes=len(reviewed)),
        frozen_eligible_source=str(old),eligible_identities=len(eligible),eligible_pending=len(pending),cohorts={k:len(v) for k,v in cohorts.items()},
        inventory_unique_identities=len(rows),inventory_states=dict(Counter(r['state'] for r in rows)),
        outside_named_lake_and_hint_states=dict(Counter(r['state'] for r in rows if r['location_scope']=='OUTSIDE_NAMED_LAKE_AND_HINT')),
        hint_unique_hashes=len(hints),named_lake_unique_hashes=len(lake_hashes),world_cells_read=0,target_executions=0,all_code_semantic_completion=False)
    (a.out/'CEAROI_PHYS_LOG_next-cohort-summary_v1.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(summary),flush=True)


if __name__=='__main__':dispatch(main)
