"""Freeze missing exact patcher identities against the accepted source map."""
import csv
import difflib
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

BASE=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120')
PREFIX='v3_new_world/modeling/scripts/_s12_patchers/'


def main(a):
    assert declared.record()['declaration']['no_world_region']
    audit=Path(__file__).parent
    shared=audit/'CEAROI_PHYS_LOG_code-coverage-map_v1.csv'
    policy=json.loads((audit/'CEAROI_PHYS_LOG_source-review-states_v1.json').read_text(encoding='utf-8'))
    with shared.open(encoding='utf-8-sig',newline='') as f:team=list(csv.DictReader(f))
    reviewed={r['sha256'] for r in team if r['semantic_review'] in policy['full_body_aliases']}
    source=BASE/'broadfamilies_r1/out/CEAROI_PHYS_LOG_broader-source-role-inventory_v1.jsonl'
    selected=[]
    for line in source.read_text(encoding='utf-8').splitlines():
        r=json.loads(line);aliases=[]
        for alias in r['aliases']:
            root,rel=alias.split(':',1)
            rel=re.sub(r'^\.claude/worktrees/[^/]+/','',rel.replace('\\','/'))
            if root=='PROJECT' and rel.startswith(PREFIX):aliases.append(dict(alias=alias,relative=rel))
        if not aliases:continue
        names=sorted({Path(v['relative']).name for v in aliases})
        row=dict(sha256=r['sha256'],path=r.get('path'),bytes=r.get('bytes'),source_state=r.get('source_state'),
            patcher_aliases=aliases,all_aliases=r['aliases'],names=names,
            exact_body_reviewed=r['sha256'] in reviewed,imports=r.get('imports',[]),dynamic_calls=r.get('dynamic_calls',[]),
            functions=r.get('functions',[]),ast_sha256=r.get('ast_sha256'),typed_literal_ast_sha256=r.get('typed_literal_ast_sha256'),
            literal_delta_count=r.get('literal_delta_count'),reading_scope=r.get('reading_scope'),
            role='UNESTABLISHED_UNTIL_ACTUAL_BODY_AND_EMBEDDED_PAYLOAD_REVIEW')
        selected.append(row)
    pending=[r for r in selected if not r['exact_body_reviewed']]
    summary=dict(selected_unique_hashes=len(selected),already_exact_body_reviewed=len(selected)-len(pending),
        pending_unique_hashes=len(pending),pending_bytes=sum(r.get('bytes') or 0 for r in pending),
        pending_origin_capture_states=dict(Counter(r['source_state'] for r in pending)),
        pending_with_direct_dynamic_calls=sum(bool(r['dynamic_calls']) for r in pending),
        pending_top_directories=dict(Counter(min(r['patcher_aliases'],key=lambda v:len(v['relative']))['relative'][len(PREFIX):].split('/')[0] if '/' in min(r['patcher_aliases'],key=lambda v:len(v['relative']))['relative'][len(PREFIX):] else '[patcher-root]' for r in pending)),
        shared=dict(path=str(shared),rows=len(team),sha256=hashlib.sha256(shared.read_bytes()).hexdigest()),
        metadata_only=True,semantic_promotions=0,world_cells_read=0,target_imports=0,target_executions=0)
    (a.out/'CEAROI_PHYS_LOG_s12-patcher-extension-scope_v1.json').write_text(json.dumps(dict(summary=summary,pending=pending,all_selected=selected),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (a.out/'CEAROI_PHYS_LOG_s12-patcher-extension-compact_v1.tsv').write_text('\n'.join('\t'.join((r['sha256'],str(r['bytes']),','.join(r['names']),str(r['path']),','.join(r['imports']))) for r in pending)+'\n',encoding='utf-8')
    frozen=BASE/'patcherext_r1/out/CEAROI_PHYS_LOG_s12-patcher-extension-scope_v1.json'
    if frozen.exists():
        prior=json.loads(frozen.read_text(encoding='utf-8'))
        # Assignment stays frozen even if another agent updates the shared map.
        pending=prior['pending']
        bodies={};capture_errors=[];groups={}
        mainroot=Path('C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding')
        for r in prior['all_selected']:
            paths=[Path(r['path'])] if r.get('path') else []
            for alias in r['all_aliases']:
                root,rel=alias.split(':',1)
                paths.append((mainroot if root=='PROJECT' else Path('F:/LP-terrain'))/rel)
            errors=[]
            for path in dict.fromkeys(paths):
                try:raw=path.read_bytes()
                except OSError as exc:errors.append(dict(path=str(path),error=type(exc).__name__));continue
                if hashlib.sha256(raw).hexdigest()!=r['sha256']:
                    errors.append(dict(path=str(path),error='FROZEN_HASH_DIFFERS'));continue
                text=raw.decode('utf-8-sig').replace('\r\r\n','\n').replace('\r\n','\n')
                bodies[r['sha256']]=text
                r.update(captured_from=str(path),captured_bytes=len(raw),capture_attempt_errors=errors)
                break
            else:
                capture_errors.append(dict(sha256=r['sha256'],errors=errors));continue
            name=min(r['names'],key=lambda n:(len(n),n))
            family=re.sub(r'_v\d+(?=(_|\.|$))','_vN',name)
            groups.setdefault(family,[]).append(r)
        sections=[];reading_map=[]
        for family,members in sorted(groups.items()):
            known=[r for r in members if r['exact_body_reviewed']]
            todo=[r for r in members if not r['exact_body_reviewed']]
            while todo:
                choices=[]
                for r in todo:
                    text=bodies[r['sha256']]
                    choices.append((len(text),r['sha256'],None,text))
                    for previous in known:
                        old=bodies[previous['sha256']]
                        delta=''.join(difflib.unified_diff(old.splitlines(True),text.splitlines(True),
                            fromfile=previous['sha256'],tofile=r['sha256'],n=5))
                        choices.append((len(delta),r['sha256'],previous,delta))
                _,chosen,previous,content=min(choices,key=lambda item:(item[0],item[1],item[2]['sha256'] if item[2] else ''))
                r=next(row for row in todo if row['sha256']==chosen)
                text=bodies[r['sha256']]
                header='\nFAMILY '+family+'\nSOURCE '+r['sha256']+' '+str(r['captured_from'])+'\n'
                header+='MODE '+('FULL_BASELINE' if previous is None else 'ALL_LITERAL_SOURCE_DELTAS')+' ORDER SIZE_SHA_NOT_AUTHORITY\n'
                sections.append((r['sha256'],header+content))
                reading_map.append(dict(sha256=r['sha256'],family=family,path=r['captured_from'],bytes=r['captured_bytes'],
                    baseline_sha256=previous['sha256'] if previous else None,mode='FULL_BASELINE' if previous is None else 'ALL_LITERAL_SOURCE_DELTAS',
                    normalized_text_sha256=hashlib.sha256(text.encode('utf-8')).hexdigest(),
                    reading_state='SOURCE_CAPTURED_NOT_YET_READ',original=r))
                known.append(r);todo.remove(r)
        chunks=[];chunk='';chunk_sources=set();chunk_map=[]
        for source_hash,section in sections:
            for line in section.splitlines(True):
                if chunk and len(chunk)+len(line)>16000:
                    chunks.append(chunk);chunk_map.append(sorted(chunk_sources));chunk='';chunk_sources=set()
                chunk+=line;chunk_sources.add(source_hash)
        if chunk:chunks.append(chunk);chunk_map.append(sorted(chunk_sources))
        for n,text in enumerate(chunks):
            (a.out/('CEAROI_PHYS_LOG_s12-patcher-reading-%03d_v1.txt'%n)).write_text(text,encoding='utf-8')
        (a.out/'CEAROI_PHYS_LOG_s12-patcher-reading-index_v1.json').write_text(json.dumps(dict(frozen_scope=str(frozen),
            identities=reading_map,errors=capture_errors,families=len(groups),reading_blocks=len(chunks),block_sources=chunk_map,
            reading_characters=sum(map(len,chunks)),semantic_promotions=0,world_cells_read=0,target_imports=0),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        summary.update(frozen_capture_identities=len(reading_map),capture_errors=len(capture_errors),families=len(groups),reading_blocks=len(chunks),reading_characters=sum(map(len,chunks)))
    print(json.dumps(summary),flush=True)


if __name__=='__main__':dispatch(main)
