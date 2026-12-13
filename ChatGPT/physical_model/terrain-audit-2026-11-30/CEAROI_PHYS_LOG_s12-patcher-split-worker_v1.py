"""Freeze disjoint family-preserving source-reading packets. No target imports."""
import hashlib
import json
import re
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

BASE = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120')

def main(a):
    assert declared.record()['declaration']['no_world_region']
    src = BASE/'patcherext_r3/out'
    index = json.loads((src/'CEAROI_PHYS_LOG_s12-patcher-reading-index_v1.json').read_text(encoding='utf-8'))
    text = ''.join((src/('CEAROI_PHYS_LOG_s12-patcher-reading-%03d_v1.txt'%n)).read_text(encoding='utf-8') for n in range(index['reading_blocks']))
    sections = re.split(r'(?=\nFAMILY )',text)
    sections = [s for s in sections if s.strip()]
    by_family = {}
    for section in sections:
        family = section.splitlines()[1][7:]
        by_family.setdefault(family,[]).append(section)
    families = list(by_family)
    total = sum(len(s) for s in sections)
    cuts = []
    for target in (total/3,2*total/3):
        sums = [sum(len(s) for f in families[:n] for s in by_family[f]) for n in range(1,len(families))]
        cuts.append(min(range(1,len(families)),key=lambda n:abs(sums[n-1]-target)))
    bounds=[0,*cuts,len(families)]
    assignments=[]
    for i,owner in enumerate(('data_lineage','process_literature','conversation_evidence')):
        selected=set(families[bounds[i]:bounds[i+1]])
        rows=[r for r in index['identities'] if r['family'] in selected]
        chunks=[];chunk='';sources=set();block_sources=[]
        for family in families[bounds[i]:bounds[i+1]]:
            for section in by_family[family]:
                sha=re.search(r'\nSOURCE ([0-9a-f]{64}) ',section).group(1)
                for line in section.splitlines(True):
                    if chunk and len(chunk)+len(line)>16000:
                        chunks.append(chunk);block_sources.append(sorted(sources));chunk='';sources=set()
                    chunk+=line;sources.add(sha)
        if chunk:chunks.append(chunk);block_sources.append(sorted(sources))
        for n,chunk in enumerate(chunks):
            (a.out/('CEAROI_PHYS_LOG_s12-%s-reading-%03d_v1.txt'%(owner,n))).write_text(chunk,encoding='utf-8')
        roster=dict(owner=owner,identities=rows,families=sorted(selected),reading_blocks=len(chunks),block_sources=block_sources,reading_characters=sum(map(len,chunks)),
            frozen_scope=index['frozen_scope'],source_capture=str(src),baseline_context='Exact accepted prior bodies or earlier complete sections of this same family; every pending predecessor stays in this disjoint subset.',
            semantic_promotions=0,target_imports=0,target_executions=0,world_cells_read=0)
        path=a.out/('CEAROI_PHYS_LOG_s12-%s-roster_v1.json'%owner)
        path.write_text(json.dumps(roster,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        assignments.append(dict(owner=owner,roster=str(path),families=len(selected),identities=len(rows),blocks=len(chunks),characters=roster['reading_characters'],sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    hashes=[r['sha256'] for r in index['identities']]
    assert len(hashes)==len(set(hashes))==417
    assert sum(r['identities'] for r in assignments)==417
    result=dict(total_alias_scope=639,prior_full_body=222,new_exact_identities=417,pending_families=len(families),assignments=assignments,no_transitive_expansion=True)
    (a.out/'CEAROI_PHYS_LOG_s12-patcher-assignment_v1.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result),flush=True)

if __name__=='__main__':dispatch(main)
