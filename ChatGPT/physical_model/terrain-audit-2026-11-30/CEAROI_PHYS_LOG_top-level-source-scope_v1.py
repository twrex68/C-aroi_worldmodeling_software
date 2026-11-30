"""Metadata-only all-alias top-level scripts scope and deterministic whole-family chunks."""
import csv
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path, PurePosixPath
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

A=Path(__file__).parent
F=Path('F:/LP-terrain/ChatGPT/world_model/evidence')
CAT=F/'au120/combined_r1/out/CEAROI_PHYS_LOG_source-groups_v1.csv'
FILES=F/'au120/combined_r1/out/CEAROI_PHYS_LOG_file-inventory_v1.csv'
SHARED=A/'CEAROI_PHYS_LOG_code-coverage-map_v1.csv'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(s):
    s=s.replace('\\','/')
    return re.sub(r'^PROJECT:\.claude/worktrees/[^/]+/', 'PROJECT:',s,flags=re.I)

def main(a):
    assert declared.record()['declaration']['no_world_region']
    csv.field_size_limit(33554432)
    cutoff=sha(SHARED)
    assert cutoff=='bb8f7e7f602715165eb0a4a429ab1038de91c15f334a156ffc3ad67a8b21d36c'
    states=set(load(A/'CEAROI_PHYS_LOG_source-review-states_v1.json')['full_body_aliases'])
    states|={'COMPLETE_SOURCE_BODY_OR_ALL_LITERAL_DELTAS_READ','COMPLETE_LITERAL_BODY_READ','FULL_BASELINE_PLUS_COMPLETE_DELTA_READ'}
    with SHARED.open(encoding='utf-8-sig',newline='') as f:shared=list(csv.DictReader(f))
    complete={r['sha256'] for r in shared if r['semantic_review'] in states}
    evidence=[]
    def walk(v):
        if isinstance(v,list):
            for x in v:walk(x)
        elif isinstance(v,dict):
            h=v.get('sha256')
            if isinstance(h,str) and any(v.get(k) in states for k in ('semantic_review','state','source_review','semantic_review_state','review_state','reading_state')):complete.add(h.lower())
            for x in v.values():
                if isinstance(x,(list,dict)):walk(x)
    for p in sorted(set(A.glob('CEAROI_PHYS_LOG_*coverage*.json'))|set(A.glob('CEAROI_PHYS_LOG_*reviewed-identities*.json'))):
        walk(load(p));evidence.append(dict(path=str(p),sha256=sha(p)))
    scratch=F/'au121/code_r33/out/CEAROI_PHYS_LOG_scratch-source-scope_v1.json'
    shell=F/'au122/shellcapture_r1/out/CEAROI_PHYS_LOG_shell-source-reading-index_v1.json'
    data=F/'au120/fivecontextscope_r1/out/CEAROI_PHYS_LOG_five-context-source-scope_v1.json'
    conv=F/'au122/recentroundscope_r1/out/CEAROI_PHYS_LOG_recent-round-source-scope_v1.json'
    assert sha(data)=='48626b49da4fcd3220a2f843a0e04c2ba207198dedc06f6615fbcfaafec890e0'
    assert sha(conv)=='e6b966bfc235f8bd2937d50cf1313758bf88dd99af9af0b593116fab84cc58bc'
    assigned={r['sha256'] for r in load(scratch)['pending']}|{r['sha256'] for r in load(shell)['records']}
    assigned|={r['sha256'] for r in load(data)['chunks'][0]['records']}
    assigned|={r['sha256'] for r in load(conv)['chunks'][0]['records']}
    bytes_by_hash=defaultdict(set)
    with FILES.open(encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f):
            if r['sha256']:bytes_by_hash[r['sha256']].add(int(r['bytes']))
    chosen={};families=defaultdict(set)
    with CAT.open(encoding='utf-8-sig',newline='') as f:
        catalog=list(csv.DictReader(f))
    assert len(catalog)==12496
    for r in catalog:
        aliases=json.loads(r['all_locations']); matching=[]
        for alias in aliases:
            n=norm(alias)
            if not n.lower().startswith('project:'):continue
            p=PurePosixPath(n.split(':',1)[1])
            if str(p.parent).lower()=='v3_new_world/modeling/scripts':matching.append(n)
        if not matching:continue
        h=r['sha256'];assert len(bytes_by_hash[h])==1
        names=sorted({PurePosixPath(n.split(':',1)[1]).name for n in matching})
        fs=sorted({re.sub(r'[_-][vr]\d+(?=[_.-]|$)','',n,flags=re.I).lower() for n in names})
        row=dict(sha256=h,bytes=next(iter(bytes_by_hash[h])),aliases=aliases,
            matching_top_level_aliases=matching,matched_names=names,naming_families=fs,
            excluded_reasons=(['EXACT_COMPLETED_BODY'] if h in complete else [])+(['EXACT_ASSIGNED_COHORT'] if h in assigned else []))
        chosen[h]=row
        for family in fs:families[family].add(h)
    # A byte identity with several meaningful aliases links their naming groups.
    parent={h:h for h in chosen}
    def find(h):
        while parent[h]!=h:parent[h]=parent[parent[h]];h=parent[h]
        return h
    for hs in families.values():
        hs=sorted(hs)
        for h in hs[1:]:parent[find(h)]=find(hs[0])
    groups=defaultdict(list)
    for h in chosen:groups[find(h)].append(h)
    ordered=[]
    for hs in groups.values():
        names=sorted({n for h in hs for n in chosen[h]['naming_families']})
        pending=[chosen[h] for h in sorted(hs) if not chosen[h]['excluded_reasons']]
        if pending:ordered.append(dict(family=names[0],all_naming_families=names,
            records=pending,excluded_predecessors=[chosen[h] for h in sorted(hs) if chosen[h]['excluded_reasons']]))
    ordered.sort(key=lambda g:g['family'])
    chunks=[];current=[];size=0;count=0
    for group in ordered:
        gb=sum(r['bytes'] for r in group['records']);gc=len(group['records'])
        if current and (size+gb>4000000 or count+gc>250):
            chunks.append(dict(families=current,records=[r for g in current for r in g['records']],source_bytes=size));current=[];size=0;count=0
        current.append(group);size+=gb;count+=gc
    if current:chunks.append(dict(families=current,records=[r for g in current for r in g['records']],source_bytes=size))
    for i,ch in enumerate(chunks):ch.update(index=i,exact_count=len(ch['records']),over_cap_indivisible_family=len(ch['records'])>250 or ch['source_bytes']>4000000)
    assert sha(SHARED)==cutoff
    result=dict(scope='PARENT_AUTHORIZED_ALL_ALIAS_TOP_LEVEL_MODELING_SCRIPTS',
        shared_rows=len(shared),shared_sha256=cutoff,all_selected=list(chosen.values()),
        pending_count=sum(c['exact_count'] for c in chunks),pending_bytes=sum(c['source_bytes'] for c in chunks),
        chunks=chunks,chunk_count=len(chunks),first_chunk_only_authorized=True,
        source_map_inputs=evidence,assigned_inputs=[dict(path=str(p),sha256=sha(p)) for p in (scratch,shell,data,conv)],
        source_body_reads=0,target_imports=0,target_executions=0,world_cells_read=0,
        selection_is_metadata_not_role_or_relevance=True)
    p=a.out/'CEAROI_PHYS_LOG_top-level-source-scope_v1.json'
    p.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps(dict(pending=result['pending_count'],bytes=result['pending_bytes'],families=len(ordered),chunks=len(chunks),first=chunks[0]['exact_count'] if chunks else 0,first_bytes=chunks[0]['source_bytes'] if chunks else 0,sha256=sha(p))))

if __name__=='__main__':dispatch(main)
