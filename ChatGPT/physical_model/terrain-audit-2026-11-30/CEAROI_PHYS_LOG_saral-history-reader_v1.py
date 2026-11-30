"""Source-only ordered documentary capture for one exact Saral integration audit."""
import hashlib,json
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch
SOURCE=Path('C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/.claude/worktrees/obligations-registry/ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md')
BASE=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/hist_r2/out')
EXPECTED='d116ad15f8efc9262c571310c09fecab317a6fa42828970de2e82571bd969d34'
def main(a):
    assert declared.record()['declaration']['no_world_region']
    raw=SOURCE.read_bytes();assert hashlib.sha256(raw).hexdigest()==EXPECTED
    dictionary=[json.loads(s) for s in (BASE/'CEAROI_PHYS_LOG_document-unique-lines_v1.jsonl').read_text(encoding='utf-8-sig').splitlines()]
    delta=next(json.loads(s) for s in (BASE/'CEAROI_PHYS_LOG_document-snapshot-deltas_v1.jsonl').read_text(encoding='utf-8-sig').splitlines() if json.loads(s)['source_sha256']==EXPECTED)
    ids=delta['insert_line_ids'];lines=raw.splitlines(keepends=True);assert len(ids)==len(lines)==3726
    table={r['line_id']:r for r in dictionary};blob=(BASE/'CEAROI_PHYS_LOG_document-unique-lines_v1.bin').read_bytes()
    assert b''.join(blob[table[i]['offset']:table[i]['offset']+table[i]['bytes']] for i in ids)==raw
    packs=[];pending=[];used=0;first=1;heading=''
    def flush(last):
        nonlocal pending,used,first
        if not pending:return
        path=a.out/('CEAROI_PHYS_LOG_saral-history-pack_%03d.txt'%len(packs));text=''.join(pending)
        path.write_text(text,encoding='utf-8')
        packs.append(dict(pack=len(packs),path=str(path),first_line=first,last_line=last,unique_line_ids=sorted(set(ids[first-1:last])),bytes=len(text.encode('utf-8')),state='CAPTURED_PENDING_BODY_REVIEW'))
        pending=[];used=0;first=last+1
    for n,(line,lid) in enumerate(zip(lines,ids),1):
        text=line.decode('utf-8-sig')
        if pending and used+len(line)>16000:flush(n-1)
        if not pending:pending.append('SOURCE_SHA256 '+EXPECTED+'\nFIRST_SOURCE_LINE '+str(n)+'\nPRECEDING_HEADING '+heading+'\n\n')
        if text.startswith('#'):heading=text.strip()
        pending.append(text);used+=len(line)
    flush(len(lines))
    report=dict(source=dict(path=str(SOURCE),sha256=EXPECTED,bytes=len(raw),lines=len(lines)),dictionary_sha256=hashlib.sha256((BASE/'CEAROI_PHYS_LOG_document-unique-lines_v1.jsonl').read_bytes()).hexdigest(),packs=packs,targets_executed=False,world_arrays_read=False)
    (a.out/'CEAROI_PHYS_LOG_saral-history-index_v1.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(packs=len(packs),source_bytes=len(raw),source_lines=len(lines),targets_executed=False)))
if __name__=='__main__':dispatch(main)
