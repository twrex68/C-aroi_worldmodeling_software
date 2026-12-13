"""Bounded documentary unique-line/context packs; no target imports or world arrays."""
import hashlib,json,re
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch
BASE=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/snapshot_r2/out')
def main(a):
    assert declared.record()['declaration']['no_world_region']
    dictionary=BASE/'CEAROI_PHYS_LOG_document-unique-lines_v1.jsonl';delta=BASE/'CEAROI_PHYS_LOG_document-snapshot-deltas_v1.jsonl'
    rows=[json.loads(x) for x in dictionary.read_text(encoding='utf-8').splitlines()];byid={r['line_id']:r for r in rows};wanted={i for i in range(800,1628)}
    states={};context={i:[] for i in wanted};order=0
    for text in delta.read_text(encoding='utf-8').splitlines():
        d=json.loads(text)
        if d['family']!='WIKI_REVIEW_RULINGS.md':continue
        old=states.get(d['previous_source_sha256'],[]);suffix=d['keep_suffix_lines'];seq=old[:d['keep_prefix_lines']]+d['insert_line_ids']+(old[-suffix:] if suffix else [])
        states[d['source_sha256']]=seq;heading=[]
        for position,i in enumerate(seq):
            value=byid[i]['display_utf8']
            if value.lstrip().startswith('#'):heading=[i,value.strip()]
            if i in wanted:context[i].append(dict(snapshot_order=order,source_sha256=d['source_sha256'],line=position+1,heading=heading,preceding_ids=seq[max(0,position-3):position],following_ids=seq[position+1:position+4]))
        order+=1
    def safe(text):
        text=re.sub(r'(?:gh[pousr]_[A-Za-z0-9_]{15,}|github_pat_[A-Za-z0-9_]{15,})','[CREDENTIAL_REDACTED]',text)
        text=re.sub(r'(?i)([?&](?:x-amz-[\w-]+|token|access_token|api_key|signature)=)[^&\s)\]]+',r'\1[CREDENTIAL_REDACTED]',text)
        return text
    index=[];pack=[];size=0;pack_ids=[]
    def flush():
        nonlocal pack,size,pack_ids
        if not pack:return
        path=a.out/('CEAROI_PHYS_LOG_wiki-late-pack_%03d.txt'%len(index));path.write_text(''.join(pack),encoding='utf-8')
        index.append(dict(path=str(path),ids=pack_ids,display_bytes=path.stat().st_size,semantic_review='CAPTURED_PENDING_SEMANTIC_READ'))
        pack=[];size=0;pack_ids=[]
    ledger=[]
    for i in range(800,1628):
        r=byid[i];t=r['display_utf8'];assert hashlib.sha256(t.encode('utf-8')).hexdigest()==r['sha256']
        first=next(c for c in context[i] if c['source_sha256']==r['first_source_sha256'] and c['line']==r['first_line'])
        block='\nID %d | first %s:%d | snapshot-order %d | occurrences %d | heading %s\n%s'%(i,r['first_source_sha256'][:12],r['first_line'],first['snapshot_order'],len(context[i]),first['heading'],safe(t))
        if pack and size+len(block)>20500:flush()
        pack.append(block);size+=len(block);pack_ids.append(i)
        ledger.append(dict(line_id=i,sha256=r['sha256'],bytes=r['bytes'],first_source_sha256=r['first_source_sha256'],first_source_path=r['first_source_path'],first_line=r['first_line'],first_context=first,snapshot_contexts=context[i],display_credential_redaction=safe(t)!=t,semantic_review='CAPTURED_PENDING_SEMANTIC_READ'))
    flush()
    (a.out/'CEAROI_PHYS_LOG_wiki-late-index_v1.json').write_text(json.dumps(dict(dictionary_sha256=hashlib.sha256(dictionary.read_bytes()).hexdigest(),delta_sha256=hashlib.sha256(delta.read_bytes()).hexdigest(),packs=index,scope='Unique documentary lines800-1627 with exact source/snapshot occurrence context; compression order not authority chronology; no canon/adoption'),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    with (a.out/'CEAROI_PHYS_LOG_wiki-late-context_v1.jsonl').open('w',encoding='utf-8') as f:
        for r in ledger:f.write(json.dumps(r,ensure_ascii=False)+'\n')
    print(json.dumps(dict(lines=len(ledger),packs=len(index),raw_text_bytes=sum(r['bytes'] for r in ledger),redacted=sum(r['display_credential_redaction'] for r in ledger),world_jobs=False)))
if __name__=='__main__':dispatch(main)
