"""Split four reserved assembly families from an existing source-only capture."""
import hashlib
import json
import re
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

BASE = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120')

def main(a):
    assert declared.record()['declaration']['no_world_region']
    src=BASE/'directsource_r1/out'
    index=json.loads((src/'CEAROI_PHYS_LOG_direct-v3-source-reading-index_v1.json').read_text(encoding='utf-8'))
    text=''.join((src/('CEAROI_PHYS_LOG_direct-v3-source-reading-%03d_v1.txt'%n)).read_text(encoding='utf-8') for n in range(index['blocks']))
    sections=[s for s in re.split(r'(?=\nFAMILY )',text) if s.strip()]
    reserved={'c1_world_master_vN.py','c1_world_raster_2km_vN.py','c1_world_stitch_vN.py','cearoi_world_stitch_lib_vN.py'}
    assignments=[]
    for owner in ('root','data_lineage'):
        rows=[r for r in index['identities'] if (r['family'] in reserved)==(owner=='root')]
        hashes={r['sha256'] for r in rows}
        chosen=[s for s in sections if re.search(r'\nSOURCE ([a-f0-9]{64}) ',s).group(1) in hashes]
        chunks=[];chunk='';seen=set();block_sources=[]
        for section in chosen:
            sha=re.search(r'\nSOURCE ([a-f0-9]{64}) ',section).group(1)
            for line in section.splitlines(True):
                if chunk and len(chunk)+len(line)>16000:
                    chunks.append(chunk);block_sources.append(sorted(seen));chunk='';seen=set()
                chunk+=line;seen.add(sha)
        if chunk:chunks.append(chunk);block_sources.append(sorted(seen))
        for n,chunk in enumerate(chunks):
            (a.out/('CEAROI_PHYS_LOG_direct-%s-reading-%03d_v1.txt'%(owner,n))).write_text(chunk,encoding='utf-8')
        result=dict(owner=owner,identities=rows,reading_blocks=len(chunks),block_sources=block_sources,reading_characters=sum(map(len,chunks)),source_capture=str(src),frozen_scope=index['frozen_scope'],semantic_promotions=0,target_imports=0,target_executions=0,world_cells_read=0)
        path=a.out/('CEAROI_PHYS_LOG_direct-%s-roster_v1.json'%owner)
        path.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        assignments.append(dict(owner=owner,identities=len(rows),families=len({r['family'] for r in rows}),blocks=len(chunks),characters=result['reading_characters'],roster=str(path),sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    assert [r['identities'] for r in assignments]==[4,208]
    result=dict(total=212,assignments=assignments,no_transitive_expansion=True)
    (a.out/'CEAROI_PHYS_LOG_direct-v3-assignment_v1.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result),flush=True)

if __name__=='__main__':dispatch(main)
