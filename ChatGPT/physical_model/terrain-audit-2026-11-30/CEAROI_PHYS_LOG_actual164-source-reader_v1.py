"""Capture the exact frozen164 source-only audit cohort; never execute targets."""
import ast
import difflib
import hashlib
import json
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

ROSTER=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/lakeclosure_r24/out/CEAROI_PHYS_LOG_lake-wrapper-actual-unread_v1.json')
def sha(b): return hashlib.sha256(b).hexdigest()

def main(a):
    assert declared.record()['declaration']['no_world_region']
    source=ROSTER.read_bytes(); roster=json.loads(source)['identities']
    assert len(roster)==164 and len({r['sha256'] for r in roster})==164
    previous=[]; records=[]
    with (a.out/'CEAROI_PHYS_LOG_actual164-source-bodies_v1.txt').open('w',encoding='utf-8') as out:
        for index,r in enumerate(roster):
            p=Path(r['path']); b=p.read_bytes(); assert sha(b)==r['sha256']
            text=b.decode('utf-8-sig'); lines=text.splitlines(keepends=True)
            tree=ast.parse(text)
            candidates=sorted(previous,key=lambda x:difflib.SequenceMatcher(None,p.stem,Path(x[1]).stem).ratio(),reverse=True)[:8]
            best=None
            for oldindex,oldpath,oldlines in candidates:
                ops=difflib.SequenceMatcher(None,oldlines,lines,autojunk=False).get_opcodes()
                cost=sum(sum(len(x.encode('utf-8')) for x in oldlines[i:j])+sum(len(x.encode('utf-8')) for x in lines[k:l]) for tag,i,j,k,l in ops if tag!='equal')
                if best is None or cost<best[0]:best=cost,oldindex,oldpath,oldlines,ops
            mode='FULL_LITERAL_BODY'
            if best and best[0]<len(b)*.75: mode='EXACT_PREVIOUS_BASELINE_ALL_LITERAL_DELTAS'
            record=dict(index=index,path=str(p),sha256=sha(b),bytes=len(b),lines=len(lines),
                source_imports=sorted({n.module or '' for n in ast.walk(tree) if isinstance(n,ast.ImportFrom)}|{z.name for n in ast.walk(tree) if isinstance(n,ast.Import) for z in n.names}),
                mode=mode,semantic_review='CAPTURED_PENDING_ACTUAL_BODY_REVIEW',target_execution='NOT_ESTABLISHED',numerical_acceptance='NOT_IMPLIED')
            out.write('\n### INDEX '+str(index)+' '+p.name+' SHA '+sha(b)+' MODE '+mode+'\n')
            if mode=='FULL_LITERAL_BODY':out.write(text)
            else:
                cost,oldindex,oldpath,oldlines,ops=best
                record['base_index']=oldindex;record['base_sha256']=roster[oldindex]['sha256'];record['base_path']=oldpath
                record['opcodes']=ops
                reconstructed=[]
                out.write('BASE INDEX '+str(oldindex)+' '+Path(oldpath).name+'\n')
                for tag,i,j,k,l in ops:
                    if tag=='equal':
                        assert oldlines[i:j]==lines[k:l]; reconstructed.extend(oldlines[i:j]); continue
                    out.write('\n'+tag.upper()+' OLD_LINES '+str((i+1,j))+' NEW_LINES '+str((k+1,l))+'\nREMOVED\n'+''.join(oldlines[i:j])+'\nINSERTED\n'+''.join(lines[k:l]))
                    reconstructed.extend(lines[k:l])
                assert ''.join(reconstructed)==text
                rebuilt=b'\xef\xbb\xbf'+''.join(reconstructed).encode('utf-8') if b.startswith(b'\xef\xbb\xbf') else ''.join(reconstructed).encode('utf-8')
                assert rebuilt==b
                record['whole_byte_reconstruction_exact']=True
            out.write('\n### END INDEX '+str(index)+'\n')
            previous.append((index,str(p),lines));records.append(record)
    result=dict(roster_path=str(ROSTER),roster_sha256=sha(source),count=164,world_cells_read=False,audited_modules_imported=False,records=records)
    (a.out/'CEAROI_PHYS_LOG_actual164-source-map_v1.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(count=164,source_bytes=sum(r['bytes'] for r in records),full=sum(r['mode']=='FULL_LITERAL_BODY' for r in records),deltas=sum(r['mode']!='FULL_LITERAL_BODY' for r in records),world_cells_read=False)))

if __name__=='__main__':dispatch(main)
