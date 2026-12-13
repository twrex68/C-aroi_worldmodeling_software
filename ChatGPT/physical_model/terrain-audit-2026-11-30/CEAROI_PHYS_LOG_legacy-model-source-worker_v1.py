"""Freeze legacy model Python complement and capture source-only baselines/deltas."""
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
MAIN=Path('C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding')
PREFIX='modeling/cearoi_model/scripts/'

def main(a):
    assert declared.record()['declaration']['no_world_region']
    audit=Path(__file__).parent
    policy=json.loads((audit/'CEAROI_PHYS_LOG_source-review-states_v1.json').read_text(encoding='utf-8'))
    states=set(policy['full_body_aliases']);reviewed={};map_errors=[]
    def add(sha,path,state):reviewed.setdefault(sha,[]).append(dict(map=str(path),state=state))
    shared=audit/'CEAROI_PHYS_LOG_code-coverage-map_v1.csv'
    with shared.open(encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f):
            if r['semantic_review'] in states:add(r['sha256'],shared,r['semantic_review'])
    def walk(v,path):
        if isinstance(v,list):
            for x in v:walk(x,path)
        elif isinstance(v,dict):
            sha=v.get('sha256');state=next((v.get(k) for k in ('semantic_review','source_review','state','semantic_review_state','review_state','reading_state') if v.get(k) in states),None)
            if isinstance(sha,str) and re.fullmatch('[a-fA-F0-9]{64}',sha) and state:add(sha.lower(),path,state)
            for x in v.values():
                if isinstance(x,(dict,list)):walk(x,path)
    maps=sorted(set(audit.glob('CEAROI_PHYS_LOG_*coverage*.json'))|set(audit.glob('CEAROI_PHYS_LOG_*reviewed-identities*.json')))
    for path in maps:
        try:walk(json.loads(path.read_text(encoding='utf-8-sig')),path)
        except (ValueError,OSError) as exc:map_errors.append(dict(path=str(path),error=str(exc)))
    exclude_path=BASE/'patcherext_r1/out/CEAROI_PHYS_LOG_s12-patcher-extension-scope_v1.json'
    excluded={r['sha256'] for r in json.loads(exclude_path.read_text(encoding='utf-8'))['pending']}
    direct_path=BASE/'directsource_r1/out/CEAROI_PHYS_LOG_direct-v3-source-scope_v1.json'
    excluded.update(r['sha256'] for r in json.loads(direct_path.read_text(encoding='utf-8'))['pending'])
    for line in (BASE/'broadfamilies_r1/out/CEAROI_PHYS_LOG_broader-source-role-inventory_v1.jsonl').read_text(encoding='utf-8').splitlines():
        q=json.loads(line)
        if any(re.sub(r'^\.claude/worktrees/[^/]+/','',s.split(':',1)[1].replace('\\','/')).startswith('v3_new_world/modeling/scripts/_s10_patchers/') for s in q['aliases'] if s.startswith('PROJECT:')):excluded.add(q['sha256'])
    selected=[]
    for line in (BASE/'broadfamilies_r1/out/CEAROI_PHYS_LOG_broader-source-role-inventory_v1.jsonl').read_text(encoding='utf-8').splitlines():
        r=json.loads(line);aliases=[]
        for alias in r['aliases']:
            root,rel=alias.split(':',1);rel=re.sub(r'^\.claude/worktrees/[^/]+/','',rel.replace('\\','/'))
            if root=='PROJECT' and rel.startswith(PREFIX) :aliases.append(alias)
        if not aliases:continue
        r.update(direct_aliases=aliases,exact_body_reviewed=r['sha256'] in reviewed,review_matches=reviewed.get(r['sha256'],[]),excluded_frozen_patcher=r['sha256'] in excluded)
        selected.append(r)
    pending=[r for r in selected if not r['exact_body_reviewed'] and not r['excluded_frozen_patcher']]
    result=dict(scope='ALL_ALIASES_LEGACY_MODEL_SCRIPTS_RECURSIVE',selected=len(selected),prior_reviewed=sum(r['exact_body_reviewed'] for r in selected),excluded_assigned_patcher=sum(not r['exact_body_reviewed'] and r['excluded_frozen_patcher'] for r in selected),pending_count=len(pending),pending_bytes=sum(r['bytes'] for r in pending),pending=pending,all_selected=selected,
        full_state_policy=str(audit/'CEAROI_PHYS_LOG_source-review-states_v1.json'),completed_maps=[str(p) for p in maps],map_errors=map_errors,shared_sha256=hashlib.sha256(shared.read_bytes()).hexdigest(),semantic_promotions=0,target_imports=0,target_executions=0,world_cells_read=0)
    (a.out/'CEAROI_PHYS_LOG_legacy-model-source-scope_v1.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (a.out/'CEAROI_PHYS_LOG_legacy-model-source-scope_v1.tsv').write_text('\n'.join('\t'.join((r['sha256'],str(r['bytes']),str(r['path']),','.join(r.get('imports',[])))) for r in pending)+'\n',encoding='utf-8')
    print(json.dumps({k:result[k] for k in ('selected','prior_reviewed','excluded_assigned_patcher','pending_count','pending_bytes','map_errors','shared_sha256')}),flush=True)
    frozen=BASE/'legacysource_r1/out/CEAROI_PHYS_LOG_legacy-model-source-scope_v1.json'
    if not frozen.exists():return
    scope=json.loads(frozen.read_text(encoding='utf-8'));rows=scope['all_selected'];bodies={};errors=[];groups={}
    for r in rows:
        paths=[Path(r['path'])]+[(MAIN if p.split(':',1)[0]=='PROJECT' else Path('F:/LP-terrain'))/p.split(':',1)[1] for p in r['aliases']]
        for path in dict.fromkeys(paths):
            try:raw=path.read_bytes()
            except OSError:continue
            if hashlib.sha256(raw).hexdigest()!=r['sha256']:continue
            text=raw.decode('utf-8-sig').replace('\r\r\n','\n').replace('\r\n','\n');bodies[r['sha256']]=text;r['captured_from']=str(path);break
        else:errors.append(dict(sha256=r['sha256'],path=r['path']));continue
        name=min(re.sub(r'^\.claude/worktrees/[^/]+/','',p.split(':',1)[1].replace('\\','/'))[len(PREFIX):] for p in r['direct_aliases']);family=re.sub(r'_v\d+(?=(_|\.|$))','_vN',name)
        groups.setdefault(family,[]).append(r)
    sections=[];identity=[]
    for family,members in sorted(groups.items()):
        known=[r for r in members if r['exact_body_reviewed']];todo=[r for r in members if not r['exact_body_reviewed'] and not r['excluded_frozen_patcher']]
        while todo:
            choices=[]
            for r in todo:
                content=bodies[r['sha256']];choices.append((len(content),r['sha256'],None,content))
                for prior in known:
                    delta=''.join(difflib.unified_diff(bodies[prior['sha256']].splitlines(True),content.splitlines(True),fromfile=prior['sha256'],tofile=r['sha256'],n=5))
                    choices.append((len(delta),r['sha256'],prior,delta))
            _,sha,prior,content=min(choices,key=lambda q:(q[0],q[1],q[2]['sha256'] if q[2] else ''))
            r=next(r for r in todo if r['sha256']==sha);mode='FULL_BASELINE' if prior is None else 'ALL_LITERAL_SOURCE_DELTAS'
            section='\nFAMILY '+family+'\nSOURCE '+sha+' '+r['captured_from']+'\nMODE '+mode+' ORDER_SIZE_SHA_NOT_AUTHORITY\n'+content
            sections.append((sha,section));identity.append(dict(sha256=sha,path=r['captured_from'],bytes=r['bytes'],family=family,mode=mode,baseline_sha256=prior['sha256'] if prior else None,reading_state='CAPTURED_NOT_YET_READ',original=r));known.append(r);todo.remove(r)
    chunks=[];block_sources=[];chunk='';seen=set()
    for sha,section in sections:
        for line in section.splitlines(True):
            if chunk and len(chunk)+len(line)>16000:chunks.append(chunk);block_sources.append(sorted(seen));chunk='';seen=set()
            chunk+=line;seen.add(sha)
    if chunk:chunks.append(chunk);block_sources.append(sorted(seen))
    for n,text in enumerate(chunks):(a.out/('CEAROI_PHYS_LOG_legacy-model-source-reading-%03d_v1.txt'%n)).write_text(text,encoding='utf-8')
    index=dict(frozen_scope=str(frozen),identities=identity,capture_errors=errors,block_sources=block_sources,blocks=len(chunks),characters=sum(map(len,chunks)),pending_families=len({r['family'] for r in identity}),semantic_promotions=0)
    (a.out/'CEAROI_PHYS_LOG_legacy-model-source-reading-index_v1.json').write_text(json.dumps(index,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(captured=len(identity),errors=errors,blocks=len(chunks),characters=index['characters'],families=index['pending_families'])),flush=True)

if __name__=='__main__':dispatch(main)
