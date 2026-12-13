"""Freeze late, not-begun families for a second reader. Source-text only."""
import hashlib
import json
import re
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

BASE=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120')

def main(a):
    assert declared.record()['declaration']['no_world_region']
    src=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/testscapture_r1/out')
    index=json.loads((src/'CEAROI_PHYS_LOG_world-tests-source-reading-index_v1.json').read_text(encoding='utf-8'))
    text=''.join((src/('CEAROI_PHYS_LOG_world-tests-source-reading-%03d_v1.txt'%n)).read_text(encoding='utf-8') for n in range(index['blocks']))
    sections=[s for s in re.split(r'(?=\nFAMILY )',text) if s.strip()]
    begun={sha for block in index['block_sources'][:1] for sha in block}
    begun_families={r['family'] for r in index['identities'] if r['sha256'] in begun}
    by_family={}
    for section in sections:
        family=section.splitlines()[1][7:]
        by_family.setdefault(family,[]).append(section)
    fresh=[f for f in by_family if f not in begun_families]
    weights={f:sum(map(len,by_family[f])) for f in fresh}
    target=sum(weights.values())/2
    cut=min(range(len(fresh)),key=lambda n:abs(sum(weights[f] for f in fresh[n:])-target))
    reserved=set(fresh[cut:])
    rows=[r for r in index['identities'] if r['family'] in reserved]
    assert not ({r['sha256'] for r in rows} & begun)
    chunks=[];chunk='';seen=set();blocks=[]
    for family in fresh[cut:]:
        for section in by_family[family]:
            sha=re.search(r'\nSOURCE ([a-f0-9]{64}) ',section).group(1)
            for line in section.splitlines(True):
                if chunk and len(chunk)+len(line)>16000:
                    chunks.append(chunk);blocks.append(sorted(seen));chunk='';seen=set()
                chunk+=line;seen.add(sha)
    if chunk:chunks.append(chunk);blocks.append(sorted(seen))
    for n,chunk in enumerate(chunks):
        (a.out/('CEAROI_PHYS_LOG_world-tests-conversation-reading-%03d_v1.txt'%n)).write_text(chunk,encoding='utf-8')
    roster=dict(owner='conversation_evidence',identities=rows,reading_blocks=len(chunks),block_sources=blocks,source_capture=str(src),families=sorted(reserved),reading_characters=sum(map(len,chunks)),baseline_context='Prior exact full-body identities recorded in each source row, or preceding pending member of the same frozen family.',semantic_promotions=0,target_imports=0,target_executions=0,world_cells_read=0)
    path=a.out/'CEAROI_PHYS_LOG_world-tests-conversation-roster_v1.json'
    path.write_text(json.dumps(roster,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    own=[r for r in index['identities'] if r['family'] not in reserved]
    (a.out/'CEAROI_PHYS_LOG_world-tests-lineage-retained-roster_v1.json').write_text(json.dumps(dict(owner='data_lineage',identities=own,source_capture=str(src),original_reading_checkpoint_inclusive=0,reserved_conversation_sha256=sorted(r['sha256'] for r in rows)),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    result=dict(total_previous=85,retained_lineage=len(own),reserved_conversation=len(rows),reserved_families=len(reserved),blocks=len(chunks),characters=roster['reading_characters'],roster=str(path),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),family_first=fresh[cut],original_packet_ids=sorted({n for n,block in enumerate(index['block_sources']) if set(block)&{r['sha256'] for r in rows}}))
    (a.out/'CEAROI_PHYS_LOG_world-tests-assignment_v1.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result),flush=True)

if __name__=='__main__':dispatch(main)
