"""Reconcile existing AST metadata with explicit completed reading states."""
import csv
import hashlib
import json
import subprocess
from collections import Counter,defaultdict
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

BASE=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120')


def main(a):
    assert declared.record()['declaration']['no_world_region']
    policy_path=Path(__file__).with_name('CEAROI_PHYS_LOG_source-review-states_v1.json')
    policy=json.loads(policy_path.read_text(encoding='utf-8'));full=set(policy['full_body_aliases'])
    shared=Path(__file__).with_name('CEAROI_PHYS_LOG_code-coverage-map_v1.csv')
    with shared.open(encoding='utf-8-sig',newline='') as f:team=list(csv.DictReader(f))
    unknown=Counter(r['semantic_review'] for r in team if r['semantic_review'] not in full|set(policy['role_only_aliases'])|set(policy['syntax_screen_only_aliases']))
    reviewed={r['sha256'] for r in team if r['semantic_review'] in full}
    local=BASE/'lakeclosure_r17/out/CEAROI_PHYS_LOG_lake-wrapper-source-coverage_v1.jsonl'
    lake=[json.loads(line) for line in local.read_text(encoding='utf-8').splitlines()]
    reviewed.update(r['sha256'] for r in lake if r['state']=='DIRECT_BODY_REVIEW')
    role={r['sha256'] for r in lake if r['state'] in ('EXACT_TYPED_LITERAL_TEMPLATE_BODY_REVIEW','THIN_BOUNDED_DISPATCH_BODY_CLASSIFIED_BY_EXPLICIT_AST_GRAMMAR')}
    catalog=BASE/'broadsource_r2/out';old=json.loads((catalog/'CEAROI_PHYS_LOG_broader-equivalence-summary_v1.json').read_text(encoding='utf-8'))
    assert old['complete_enumerated_identity_processing']
    records=[json.loads(line) for line in (catalog/'CEAROI_PHYS_LOG_broader-source-equivalence_v1.jsonl').read_text(encoding='utf-8').splitlines()]
    main_root=Path('C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding')
    git_roots={main_root}
    for r in records:
        for alias in r['aliases']:
            prefix='.claude/worktrees/'
            rel=alias.split(':',1)[1]
            if alias.startswith('PROJECT:') and rel.startswith(prefix):git_roots.add(main_root/prefix/rel[len(prefix):].split('/')[0])
    tracked={};git_errors=[]
    for root in sorted(git_roots,key=str):
        if not (root/'.git').exists():continue
        done=subprocess.run(['git','-C',str(root),'ls-files','--full-name','-z'],capture_output=True,check=False,timeout=30)
        if done.returncode:git_errors.append(dict(root=str(root),state='GIT_INDEX_UNAVAILABLE',returncode=done.returncode));continue
        tracked[str(root).lower()]={p.lower() for p in done.stdout.decode('utf-8').split('\0') if p}
    hints_path=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au121/code_r2/out/CEAROI_PHYS_LOG_hint-identity-map_v1.csv')
    with hints_path.open(encoding='utf-8-sig',newline='') as f:hints={r['sha256'] for r in csv.DictReader(f)}
    lake_hashes={r['sha256'] for r in lake};by_ast=defaultdict(list)
    for r in records:
        if r.get('ast_sha256'):by_ast[r['ast_sha256']].append(r['sha256'])
    for r in records:
        h=r['sha256'];r['source_body_review']='EXACT_HASH_FULL_BODY_READ' if h in reviewed else 'NOT_ESTABLISHED'
        closed=[v for v in by_ast.get(r.get('ast_sha256'),[]) if v in reviewed]
        r['exact_ast_reviewed_baselines']=closed
        r['syntax_relation']='DIRECT_REVIEWED_BYTES' if h in reviewed else 'EXACT_AST_MATCH_REVIEWED_BASELINE_CONTEXT_STILL_SEPARATE' if closed else 'NO_EXACT_REVIEWED_MODULE_AST_BASELINE'
        r['reading_scope']='NAMED_LAKE_OR_HINT' if h in lake_hashes|hints else 'OUTSIDE_NAMED_LAKE_AND_HINT'
        r['semantic_reading_state']='FULL_BODY_REVIEWED_EXACT_HASH' if h in reviewed else 'LIMITED_TEMPLATE_OR_THIN_DISPATCH_PROOF' if h in role else 'SEMANTIC_REVIEW_UNESTABLISHED'
        r['allowed_call_screen_cannot_close_role']=True
        candidates=r.get('package_manifest_evidence',[])
        valid=[m for m in candidates if isinstance(m.get('name'),str) and m['name'].strip()]
        r['package_metadata_candidates_without_name']=[m for m in candidates if m not in valid]
        r['package_manifest_evidence']=valid
        tracked_aliases=[]
        for alias in r['aliases']:
            if not alias.startswith('PROJECT:'):continue
            rel=alias.split(':',1)[1];root=main_root
            if rel.startswith('.claude/worktrees/'):
                tail=rel[len('.claude/worktrees/'):];name,sep,rel=tail.partition('/')
                if not sep:continue
                root=main_root/'.claude/worktrees'/name
            if rel.lower() in tracked.get(str(root).lower(),set()):tracked_aliases.append(dict(root=str(root),path=rel))
        r['current_git_index_membership']=tracked_aliases
        r['ownership_status']='PINNED_BYTES_UNAVAILABLE' if r['source_state']=='PINNED_BYTES_UNAVAILABLE' else 'INSTALLED_DISTRIBUTION_RECORD_MEMBERSHIP' if r.get('installed_distribution_records') else 'PACKAGE_MANIFEST_WITH_EXPLICIT_NAME' if valid else 'PROJECT_SOURCE_IN_CURRENT_GIT_INDEX' if tracked_aliases else 'PROJECT_OR_FSTORE_SOURCE_WITHOUT_CURRENT_INDEX_MEMBERSHIP'
        if r.get('typed_literal_baseline'):r['typed_literal_baseline']['full_body_reviewed']=r['typed_literal_baseline']['sha256'] in reviewed
    with (a.out/'CEAROI_PHYS_LOG_broader-source-reconciled_v1.jsonl').open('w',encoding='utf-8') as f:
        for r in records:f.write(json.dumps(r,ensure_ascii=False)+'\n')
    with (a.out/'CEAROI_PHYS_LOG_broader-function-groups-reconciled_v1.jsonl').open('w',encoding='utf-8') as f:
        with (catalog/'CEAROI_PHYS_LOG_broader-function-groups_v1.jsonl').open(encoding='utf-8') as source:
            for line in source:
                r=json.loads(line)
                for m in r['members']:m['reviewed']=m['source'] in reviewed
                r['reviewed_body_member']=any(m['reviewed'] for m in r['members']);f.write(json.dumps(r,ensure_ascii=False)+'\n')
    result=dict(source_catalog=str(catalog),state_policy=dict(path=str(policy_path),sha256=hashlib.sha256(policy_path.read_bytes()).hexdigest()),
        shared_map=dict(path=str(shared),sha256=hashlib.sha256(shared.read_bytes()).hexdigest(),rows=len(team)),unknown_shared_states=dict(unknown),
        inventory_identities=len(records),semantic_reading_states=dict(Counter(r['semantic_reading_state'] for r in records)),
        syntax_relations=dict(Counter(r['syntax_relation'] for r in records)),
        outside_named_lake_and_hint_states=dict(Counter(r['semantic_reading_state'] for r in records if r['reading_scope']=='OUTSIDE_NAMED_LAKE_AND_HINT')),
        ownership_states=dict(Counter(r.get('ownership_status','UNAVAILABLE') for r in records)),
        git_index_roots=[dict(root=k,tracked_paths=len(v)) for k,v in tracked.items()],git_index_errors=git_errors,
        world_cells_read=0,target_imports=0,target_executions=0,source_reopened=False,all_code_semantic_review_complete=False,
        limitation='Exact AST/body syntax equivalence and typed-literal deltas are explicitly separate from direct reading, imported/global context, execution and physical/author acceptance. Allowed-call syntax screens provide no semantic closure.')
    (a.out/'CEAROI_PHYS_LOG_broader-reconciliation-summary_v1.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result),flush=True)


if __name__=='__main__':dispatch(main)
