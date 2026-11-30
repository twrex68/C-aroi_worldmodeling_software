"""Metadata-only all-alias reconciliation; locations never establish source roles."""
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path, PurePosixPath
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

A=Path(__file__).parent
B=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/combined_r1/out')
SHARED=A/'CEAROI_PHYS_LOG_code-coverage-map_v1.csv'
FULL={'COMPLETE_BASELINE_AND_ALL_LINE_DIFF_READ','COMPLETE_EXECUTABLE_BODY_READ','COMPLETE_LITERAL_BASELINE_AND_ALL_DELTAS_READ',
      'COMPLETE_LITERAL_BODY_READ','COMPLETE_SOURCE_BODY_OR_ALL_LITERAL_DELTAS_READ','COMPLETE_SOURCE_BODY_READ','DIRECT_BODY_REVIEW',
      'FULL_BASELINE_PLUS_COMPLETE_DELTA_READ','FULL_LITERAL_BASELINE_AND_ALL_DELTAS_READ','FULL_LITERAL_SOURCE_BODY_READ',
      'OPERATION_BASELINE_AND_TRANSITIONS_READ','OPERATIVE_BASELINE_AND_REPLACEMENTS_READ'}
LIMITED={'EXACT_TYPED_LITERAL_TEMPLATE_BODY_REVIEW','THIN_DISPATCH_BODY_REVIEW','EXACT_THIN_DISPATCH_BODY_REVIEW'}
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def norm(alias):
    root,rel=alias.split(':',1);rel=rel.replace('\\','/')
    rel=re.sub(r'^\.claude/worktrees/[^/]+/','',rel,flags=re.I)
    return root.upper()+':'+rel.lower()
def bucket(alias):
    root,rel=alias.split(':',1);parent=str(PurePosixPath(rel).parent)
    if '/.python-packages/' in '/'+rel:
        prefix,sub=rel.split('.python-packages/',1)
        return root+':'+prefix+'.python-packages/'+sub.split('/')[0]
    return root+':'+parent
def choose(aliases):
    dependency=[a for a in aliases if '/.python-packages/' in '/'+a.split(':',1)[1]]
    candidates=dependency or aliases
    return min(candidates,key=lambda a:('/code_store/' in a,'/source_snapshot/' in a,not a.startswith('PROJECT:'),len(a),a))

def main(a):
    assert declared.record()['declaration']['no_world_region']
    csv.field_size_limit(16*1024*1024)
    assert sha(SHARED)=='2244e1d4b6c087f5432dfb482980550a9a2f00b9c5a39ee5840e8f1afebb5987'
    with SHARED.open(encoding='utf-8-sig',newline='') as f: shared=list(csv.DictReader(f))
    known={r['sha256']:r for r in shared};assert len(known)==4598
    sizes={};size_aliases=defaultdict(list)
    inv=B/'CEAROI_PHYS_LOG_file-inventory_v1.csv'
    with inv.open(encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f):
            if not r['sha256']:continue
            h=r['sha256'];n=int(r['bytes'])
            if h in sizes: assert sizes[h]==n
            sizes[h]=n;size_aliases[h].append(r['root']+':'+r['path'])
    catalog=B/'CEAROI_PHYS_LOG_source-groups_v1.csv'
    with catalog.open(encoding='utf-8-sig',newline='') as f: groups=list(csv.DictReader(f))
    assert len(groups)==12496
    exclusive=defaultdict(lambda:Counter(identities=0,source_bytes=0))
    presence=defaultdict(lambda:Counter(identities=0,source_bytes=0))
    counts=Counter();bytes_by_state=Counter();vendor=Counter();vendor_bytes=Counter()
    rows=[];catalog_hashes=set()
    for r in groups:
        h=r['sha256'];catalog_hashes.add(h);n=sizes[h]
        aliases=json.loads(r['all_locations']);normalized=sorted({norm(x) for x in aliases})
        state=known[h]['semantic_review'] if h in known else 'SEMANTIC_BODY_REVIEW_UNESTABLISHED_AT_SHARED_CUTOFF'
        group='FULL_BODY_OR_COMPLETE_TRANSITIONS' if state in FULL else 'LIMITED_TEMPLATE_OR_DISPATCH_PROOF' if state in LIMITED else 'SEMANTIC_BODY_REVIEW_UNESTABLISHED'
        counts[group]+=1;bytes_by_state[group]+=n
        deps=[x for x in aliases if '/.python-packages/' in '/'+x.replace('\\','/').lower().split(':',1)[1]]
        selected=choose(normalized);loc=bucket(selected);locs=sorted({bucket(x) for x in normalized})
        row=dict(sha256=h,bytes=n,review_group=group,exact_review_state=state,aliases=aliases,normalized_aliases=normalized,
                 all_location_buckets=locs,deterministic_primary_alias=selected,deterministic_location=loc,
                 dependency_tree_origin_exact_aliases=deps,
                 current_installed_package_membership='NOT_ESTABLISHED_BY_THIS_LOCATION_RECONCILIATION',source_role='NOT_INFERRED_FROM_LOCATION_OR_IMPORT')
        rows.append(row)
        if group=='SEMANTIC_BODY_REVIEW_UNESTABLISHED':
            exclusive[loc].update(identities=1,source_bytes=n)
            for location in locs:presence[location].update(identities=1,source_bytes=n)
            packages={x.split('.python-packages/',1)[1].split('/')[0] for x in normalized if '.python-packages/' in x}
            for package in packages:vendor[package]+=1;vendor_bytes[package]+=n
    pending=[r for r in rows if r['review_group']=='SEMANTIC_BODY_REVIEW_UNESTABLISHED']
    assert sum(v['identities'] for v in exclusive.values())==len(pending)
    assert sum(v['source_bytes'] for v in exclusive.values())==sum(r['bytes'] for r in pending)
    output=a.out/'CEAROI_PHYS_LOG_source-remainder-all-aliases_v1.jsonl'
    with output.open('w',encoding='utf-8',newline='\n') as f:
        for row in rows:f.write(json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n')
    locations=[dict(location=k,**v) for k,v in sorted(exclusive.items(),key=lambda kv:(-kv[1]['source_bytes'],kv[0]))]
    with (a.out/'CEAROI_PHYS_LOG_source-remainder-location_v1.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=['location','identities','source_bytes']);writer.writeheader();writer.writerows(locations)
    report=dict(shared=dict(path=str(SHARED),sha256=sha(SHARED),unique_hashes=len(known)),catalog=dict(path=str(catalog),sha256=sha(catalog),unique_hashes=len(groups)),
                file_inventory=dict(path=str(inv),sha256=sha(inv)),catalog_review_groups=dict(counts),catalog_source_bytes_by_group=dict(bytes_by_state),
                reviewed_map_hashes_outside_catalog=sorted(set(known)-catalog_hashes),all_catalog_alias_paths=sum(len(r['aliases']) for r in rows),
                semantic_pending_hashes=len(pending),semantic_pending_source_bytes=sum(r['bytes'] for r in pending),
                dependency_tree_origin_pending_by_package=dict(vendor),dependency_tree_origin_pending_bytes_by_package=dict(vendor_bytes),
                primary_location_policy='Normalize slash/case and one leading worktree prefix; prefer exact dependency-tree alias if present, else non-code_store/non-source_snapshot PROJECT aliases, shortest then lexical. This is location accounting only.',
                exclusive_primary_locations=locations,all_alias_location_presence=[dict(location=k,**v) for k,v in sorted(presence.items())],
                all_alias_presence_is_overlapping=True,unique_source_bytes_are_not_physical_duplicate_storage=True,
                inventory_errors_and_exclusions='Original166 traversal errors/exclusions retained; no fresh traversal or source availability claim.',
                all_alias_ledger=dict(path=str(output),sha256=sha(output)),source_only=True,targets_imported=0,targets_executed=0,world_cells_read=0,
                new_body_cohorts_assigned=0,new_semantic_promotions=0)
    p=a.out/'CEAROI_PHYS_LOG_source-remainder-location_v1.json';p.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:report[k] for k in ['catalog_review_groups','semantic_pending_hashes','semantic_pending_source_bytes','dependency_tree_origin_pending_by_package','reviewed_map_hashes_outside_catalog']}))

if __name__=='__main__':dispatch(main)
