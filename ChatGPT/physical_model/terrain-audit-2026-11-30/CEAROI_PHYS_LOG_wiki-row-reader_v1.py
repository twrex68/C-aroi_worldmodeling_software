"""Exact documentary row-family baselines and word-token deltas, source-only."""
import difflib,hashlib,json,re
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch
BASE=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/snapshot_r2/out')
def main(a):
    assert declared.record()['declaration']['no_world_region']
    records=[json.loads(x) for x in (BASE/'CEAROI_PHYS_LOG_document-unique-lines_v1.jsonl').read_text(encoding='utf-8').splitlines()]
    contexts={r['line_id']:r for r in map(json.loads,(Path('F:/LP-terrain/ChatGPT/world_model/evidence/au121/wiki_r1/out')/'CEAROI_PHYS_LOG_wiki-late-context_v1.jsonl').read_text(encoding='utf-8').splitlines())}
    groups={}
    for r in records:
        if not 800<=r['line_id']<=1627:continue
        text=r['display_utf8'];m=re.match(r'\|\s*([^|]{1,70})\|',text)
        key=m[1].strip() if m else ('HEADING:' if text.lstrip().startswith('#') else 'TEXT:')+text[:100].strip()
        groups.setdefault(key,[]).append(r)
    index=[];screen=[]
    for number,(key,rows) in enumerate(groups.items()):
        dest=a.out/('CEAROI_PHYS_LOG_wiki-row_%03d.txt'%number);parts=[];prior=None;transitions=[]
        for r in rows:
            c=contexts[r['line_id']];text=r['display_utf8'];assert hashlib.sha256(text.encode('utf-8')).hexdigest()==r['sha256']
            parts.append('\nID %d | SHA %s | first %s:%d | compression snapshot %d | heading %s\n'%(r['line_id'],r['sha256'],r['first_source_sha256'][:12],r['first_line'],c['first_context']['snapshot_order'],c['first_context']['heading']))
            if prior is None:parts.extend(('COMPLETE_BASELINE\n',text))
            else:
                old=re.findall(r'\S+\s*',prior);new=re.findall(r'\S+\s*',text);operations=difflib.SequenceMatcher(None,old,new,autojunk=False).get_opcodes();reconstructed=[]
                for op,i,j,k,l in operations:
                    reconstructed.extend(old[i:j] if op=='equal' else new[k:l])
                    if op!='equal':
                        parts.append('\n%s old tokens[%d:%d] new tokens[%d:%d]\nCONTEXT_BEFORE %s\nREMOVED %s\nADDED %s\nCONTEXT_AFTER %s\n'%(op,i,j,k,l,''.join(old[max(0,i-14):i]),''.join(old[i:j]),''.join(new[k:l]),''.join(old[j:j+14])))
                assert ''.join(reconstructed)==text
                transitions.append(dict(line_id=r['line_id'],predecessor=rows[len(transitions)]['line_id'],exact_reconstruction=True))
            prior=text
        dest.write_text(''.join(parts),encoding='utf-8')
        headings=sorted({str(contexts[r['line_id']]['first_context']['heading']) for r in rows})
        index.append(dict(group=number,key=key,line_ids=[r['line_id'] for r in rows],path=str(dest),bytes=dest.stat().st_size,first_source_contexts=[dict(line_id=r['line_id'],**contexts[r['line_id']]['first_context']) for r in rows],transitions=transitions,semantic_review='CAPTURED_PENDING_SCOPE_SCREEN'))
        title=re.sub(r'\s+',' ',rows[0]['display_utf8']).strip()[:230]
        screen.append('%d | %s | IDs %s | bytes %d | headings %s\nFIRST %s\n'%(number,key,','.join(str(r['line_id']) for r in rows),dest.stat().st_size,headings,title))
    (a.out/'CEAROI_PHYS_LOG_wiki-row-index_v1.json').write_text(json.dumps(dict(groups=index,scope='All relevant/ambiguous prose requires actual baseline and complete delta reading; indexing not semantics; compression order not chronology'),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (a.out/'CEAROI_PHYS_LOG_wiki-row-screen_v1.txt').write_text('\n'.join(screen),encoding='utf-8')
    print(json.dumps(dict(groups=len(index),display_bytes=sum(r['bytes'] for r in index),scope_screen_bytes=sum(map(len,screen)),lines=sum(len(r['line_ids']) for r in index),world_jobs=False)))
if __name__=='__main__':dispatch(main)
