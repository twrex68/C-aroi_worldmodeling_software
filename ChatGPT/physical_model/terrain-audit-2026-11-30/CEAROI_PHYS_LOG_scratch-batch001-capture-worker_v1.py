"""Capture only the assigned corrected scratch family batch, never import targets."""
import csv
import difflib
import hashlib
import json
import re
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

MAIN=Path('C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding')
SCOPE=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au121/code_r33/out/CEAROI_PHYS_LOG_scratch-source-scope_v1.json')

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def main(a):
    assert declared.record()['declaration']['no_world_region']
    audit=Path(__file__).parent
    assert digest(SCOPE.read_bytes())=='b76fda84cc42826c1b4bc8dd540b60b2c3b06dce5f97159e47a171bff3cbcb06'
    scope=json.loads(SCOPE.read_text(encoding='utf-8-sig'))
    recon_path=audit/'CEAROI_PHYS_LOG_scratch-family-reconciliation_v1.json'
    recon=json.loads(recon_path.read_text(encoding='utf-8-sig'))
    batch=next(b for b in recon['corrected_batches'] if b['index']==1)
    hashes=set(batch['hashes'])
    assert len(hashes)==137 and batch['source_bytes']==940872
    assert not hashes & set(recon['corrected_batch000_hashes'])
    by_hash={r['sha256']:dict(r) for r in scope['pending']}
    rows=[by_hash[h] for h in batch['hashes']]
    assert sum(r['bytes'] for r in rows)==940872
    families={h:f['family'] for f in recon['corrected_families'] for h in f['hashes']}
    assert all(set(f['hashes'])<=hashes or not set(f['hashes'])&hashes for f in recon['corrected_families'])
    states=set(json.loads((audit/'CEAROI_PHYS_LOG_source-review-states_v1.json').read_text(encoding='utf-8'))['full_body_aliases'])
    complete=set()
    shared=audit/'CEAROI_PHYS_LOG_code-coverage-map_v1.csv'
    with shared.open(encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f):
            if r['semantic_review'] in states:complete.add(r['sha256'])
    def walk(v):
        if isinstance(v,list):
            for item in v:walk(item)
        elif isinstance(v,dict):
            h=v.get('sha256')
            if isinstance(h,str) and any(v.get(k) in states for k in ('semantic_review','source_review','state','semantic_review_state','review_state','reading_state')):
                complete.add(h.lower())
            for value in v.values():
                if isinstance(value,(list,dict)):walk(value)
    maps=sorted(set(audit.glob('CEAROI_PHYS_LOG_*coverage*.json'))|set(audit.glob('CEAROI_PHYS_LOG_*reviewed-identities*.json')))
    for path in maps:walk(json.loads(path.read_text(encoding='utf-8-sig')))
    assert not hashes&complete,sorted(hashes&complete)
    bodies={};groups={};errors=[]
    for r in rows:
        attempts=[]
        aliases=sorted(r['aliases'],key=lambda p:(not p.startswith('PROJECT:.claude/worktrees/obligations-registry/'),not p.startswith('PROJECT:v3_new_world/'),len(p),p))
        for alias in aliases:
            if not alias.startswith('PROJECT:'):continue
            path=MAIN/alias[len('PROJECT:'):].replace('\\','/')
            try:raw=path.read_bytes()
            except OSError as exc:attempts.append(dict(path=str(path),error=str(exc)));continue
            if digest(raw)!=r['sha256']:
                attempts.append(dict(path=str(path),error='EXACT_HASH_MISMATCH',actual_sha256=digest(raw)));continue
            break
        else:errors.append(dict(sha256=r['sha256'],attempts=attempts));continue
        assert len(raw)==r['bytes']
        try:text=raw.decode('utf-8-sig');encoding='utf-8-sig'
        except UnicodeDecodeError:text=raw.decode('cp1252');encoding='cp1252'
        custody=a.out/('CEAROI_PHYS_LOG_scratch-batch001-source-'+r['sha256']+'_v1.txt')
        custody.write_bytes(raw)
        bodies[r['sha256']]=text.replace('\r\r\n','\n').replace('\r\n','\n')
        r.update(path=str(path),source_capture_path=str(custody),encoding=encoding,capture_attempts=attempts,family=families[r['sha256']])
        groups.setdefault(r['family'],[]).append(r)
    assert not errors,errors
    sections=[];identities=[]
    for family,members in sorted(groups.items()):
        known=[];todo=members.copy()
        while todo:
            choices=[]
            for r in todo:
                text=bodies[r['sha256']]
                choices.append((len(text),r['sha256'],None,text))
                for prior in known:
                    delta=''.join(difflib.unified_diff(bodies[prior['sha256']].splitlines(True),text.splitlines(True),fromfile=prior['sha256'],tofile=r['sha256'],n=5))
                    choices.append((len(delta),r['sha256'],prior,delta))
            _,h,prior,text=min(choices,key=lambda q:(q[0],q[1],q[2]['sha256'] if q[2] else ''))
            r=next(r for r in todo if r['sha256']==h)
            mode='FULL_BASELINE' if prior is None else 'ALL_LITERAL_SOURCE_DELTAS'
            section='\nFAMILY '+family+'\nSOURCE '+h+' '+r['path']+'\nMODE '+mode+' ORDER_SIZE_SHA_NOT_AUTHORITY\n'+text
            sections.append((h,section))
            identities.append(dict(sha256=h,path=r['path'],bytes=r['bytes'],aliases=r['aliases'],family=family,mode=mode,baseline_sha256=prior['sha256'] if prior else None,reading_state='CAPTURED_NOT_YET_READ',original=r))
            known.append(r);todo.remove(r)
    chunks=[];block_sources=[];chunk='';seen=set()
    for h,section in sections:
        for line in section.splitlines(True):
            if chunk and len(chunk)+len(line)>16000:
                chunks.append(chunk);block_sources.append(sorted(seen));chunk='';seen=set()
            chunk+=line;seen.add(h)
    if chunk:chunks.append(chunk);block_sources.append(sorted(seen))
    for n,text in enumerate(chunks):(a.out/('CEAROI_PHYS_LOG_scratch-batch001-reading-%03d_v1.txt'%n)).write_text(text,encoding='utf-8')
    result=dict(scope='PARENT_FROZEN_CORRECTED_SCRATCH_BATCH001_ONLY',frozen_scope=str(SCOPE),frozen_scope_sha256=digest(SCOPE.read_bytes()),
        family_reconciliation=str(recon_path),family_reconciliation_sha256=digest(recon_path.read_bytes()),shared_sha256=digest(shared.read_bytes()),
        prior_map_conflicts=[],identities=identities,identity_count=len(identities),source_bytes=sum(r['bytes'] for r in identities),families=len(groups),capture_errors=errors,
        blocks=len(chunks),characters=sum(map(len,chunks)),block_sources=block_sources,semantic_promotions=0,target_imports=0,target_executions=0,world_cells_read=0)
    dest=a.out/'CEAROI_PHYS_LOG_scratch-batch001-reading-index_v1.json'
    dest.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:result[k] for k in ('identity_count','source_bytes','families','capture_errors','blocks','characters','shared_sha256')}),flush=True)

if __name__=='__main__':dispatch(main)
