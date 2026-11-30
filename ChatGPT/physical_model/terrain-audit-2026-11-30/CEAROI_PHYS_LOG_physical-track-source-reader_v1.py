"""Capture the frozen48 physical-track sources, never import/execute targets."""
import ast
import difflib
import hashlib
import json
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

ROSTER=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/phyfreeze_r1/out/CEAROI_PHYS_LOG_physical-track-source-roster_v1.json')
def sha(b):return hashlib.sha256(b).hexdigest()
def main(a):
    assert declared.record()['declaration']['no_world_region']
    frozen=ROSTER.read_bytes(); roster=json.loads(frozen)['identities'];assert len(roster)==48
    old=[];records=[]
    with (a.out/'CEAROI_PHYS_LOG_physical-track-source-bodies_v1.txt').open('w',encoding='utf-8') as f:
        for i,r in enumerate(roster):
            p=Path(r['path']);b=p.read_bytes();assert sha(b)==r['sha256']
            t=b.decode('utf-8-sig');lines=t.splitlines(keepends=True);tree=ast.parse(t)
            best=None
            for j,path,prev in sorted(old,key=lambda x:difflib.SequenceMatcher(None,p.stem,Path(x[1]).stem).ratio(),reverse=True)[:8]:
                ops=difflib.SequenceMatcher(None,prev,lines,autojunk=False).get_opcodes()
                cost=sum(sum(len(x.encode('utf-8')) for x in prev[a:b])+sum(len(x.encode('utf-8')) for x in lines[c:d]) for tag,a,b,c,d in ops if tag!='equal')
                if best is None or cost<best[0]:best=cost,j,path,prev,ops
            mode='FULL_LITERAL_BODY'
            if best and best[0]<len(b)*.75:mode='EXACT_BASELINE_ALL_LITERAL_DELTAS'
            rec=dict(index=i,path=str(p),sha256=sha(b),bytes=len(b),lines=len(lines),mode=mode,
                source_imports=sorted({n.module or '' for n in ast.walk(tree) if isinstance(n,ast.ImportFrom)}|{z.name for n in ast.walk(tree) if isinstance(n,ast.Import) for z in n.names}),
                literal_source_data_versions=sorted({n.value for n in ast.walk(tree) if isinstance(n,ast.Constant) and isinstance(n.value,str) and any(e in n.value for e in ('.json','.npz','.npy','.py','.ps1','.csv','.geojson','.tif'))}),
                semantic_review='CAPTURED_PENDING_ACTUAL_BODY_READING',target_execution='NOT_ESTABLISHED')
            f.write('\n### INDEX '+str(i)+' '+p.name+' SHA '+sha(b)+' MODE '+mode+'\n')
            if mode=='FULL_LITERAL_BODY':f.write(t)
            else:
                _,j,path,prev,ops=best;rec.update(base_index=j,base_sha256=roster[j]['sha256'],opcodes=ops)
                f.write('BASE INDEX '+str(j)+' '+Path(path).name+'\n');rebuilt=[]
                for tag,old_start,old_stop,new_start,new_stop in ops:
                    if tag=='equal':assert prev[old_start:old_stop]==lines[new_start:new_stop];rebuilt.extend(prev[old_start:old_stop]);continue
                    f.write('\n'+tag.upper()+' OLD_LINES '+str((old_start+1,old_stop))+' NEW_LINES '+str((new_start+1,new_stop))+'\nREMOVED\n'+''.join(prev[old_start:old_stop])+'\nINSERTED\n'+''.join(lines[new_start:new_stop]));rebuilt.extend(lines[new_start:new_stop])
                assert ''.join(rebuilt)==t
                full=(''.join(rebuilt)).encode('utf-8');original=p.read_bytes()
                assert full==(original[3:] if original.startswith(b'\xef\xbb\xbf') else original)
                rec['whole_byte_reconstruction_exact']=True
            f.write('\n### END INDEX '+str(i)+'\n');old.append((i,str(p),lines));records.append(rec)
    result=dict(roster_path=str(ROSTER),roster_sha256=sha(frozen),count=48,records=records,world_cells_read=False,audited_modules_imported=False)
    (a.out/'CEAROI_PHYS_LOG_physical-track-source-map_v1.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(count=48,full=sum(r['mode']=='FULL_LITERAL_BODY' for r in records),deltas=sum(r['mode']!='FULL_LITERAL_BODY' for r in records),source_bytes=sum(r['bytes'] for r in records))))
if __name__=='__main__':dispatch(main)
