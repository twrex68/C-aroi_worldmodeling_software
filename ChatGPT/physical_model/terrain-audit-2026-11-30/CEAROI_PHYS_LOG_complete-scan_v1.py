"""Complete metadata enumeration and bounded source hashing, not terrain decoding.

Every enumerated file receives a conservative retention class. That class is
not scientific validation, runtime liveness proof, or permission to remove.
Git internals, links and this job's changing outputs are explicit exclusions.
"""
import collections
import csv
import gzip
import hashlib
import json
import os
import sqlite3
import stat
import time
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

CODE={'.py','.ps1','.sh','.r','.jl','.js','.ts','.cs','.cmd','.bat'}
DATA={'.tif','.tiff','.npy','.npz','.vrt','.nc','.las','.laz','.gpkg','.shp','.geojson','.gpx','.gtx','.hgt','.asc','.img','.grd'}
RECORD={'.json','.jsonl','.csv','.txt','.md','.odt','.ods','.docx','.pdf','.yaml','.yml'}
RULES={
'CACHE':('PROPOSE_REGENERABLE','Compiled/download/tool cache; no unique authored model state established. Approval and live-process checks required.'),
'ENVIRONMENT':('KEEP_DEPENDENCY','Installed environment or package distribution; preserve current reproducibility, do not conflate with terrain source.'),
'APPROVED_CONSTRUCTION':('KEEP_REQUIRED','Approved construction recipe or protected retained bundle; exact sample acceptance does not accept descendants.'),
'CURRENT_LIBRARY_TEST':('KEEP_REUSABLE','Current-checkout library/test/control source. Existing tests or imports justify preservation; individual production readiness remains separate.'),
'RULE_CONTROL':('KEEP_REQUIRED','Authored ruling, control, project gate or reference-use profile; preserve specificity and provenance.'),
'REFERENCE':('KEEP_ROLE_BOUND','Reference/source survey or measured example. Preserve licence/datum/role restrictions; not authority to paste Earth terrain.'),
'PUBLISHED_RESTART':('KEEP_CONTROLLED','Published product/restart/release may own active controls or GIS paths. Resolve active manifest ownership before retirement.'),
'REJECTED_EXPERIMENT':('HISTORICAL_REVIEW','Known rejected or failed generator output. Not a continuation seed; unique failure witnesses and test dependencies may still be useful.'),
'HISTORICAL_SOURCE':('ARCHIVE_SOURCE','Historical producer/snapshot/patcher. Preserve unique fixes and exact run reconstruction; duplicate copies are compaction candidates, not presumed dead code.'),
'RUN_EVIDENCE':('ARCHIVE_EVIDENCE','Run receipt, diagnostic, checkpoint or intermediate. Preserve compact failure/restart evidence; review bulk payloads against consumers before deletion.'),
'AUDIT_MATERIAL':('ARCHIVE_AUDIT','Audit inventory/report/working material. Retain final decisions, sources and reproducible builders; old intermediates are low-priority review candidates.'),
'PROJECT_CONTEXT':('PRESERVE_CONTEXT','Other worldbuilding/canon/project content; scan coverage does not authorize terrain cleanup of unrelated work.'),
'UNRESOLVED_DATA':('HOLD_DATA_REVIEW','Dataset with no demonstrated current or retirement binding in this scan; filenames/age cannot establish uselessness.'),
}


def longpath(path):
    value=os.path.abspath(path)
    return value if value.startswith('\\\\?\\') else '\\\\?\\'+value


def group(relative,root):
    parts=relative.split('/')
    if root=='FSTORE' and parts[:3]==['ChatGPT','world_model','evidence']:
        return '/'.join(parts[:4])
    if '.claude' in parts and 'worktrees' in parts:
        k=parts.index('worktrees')
        return '/'.join(parts[:k+2])
    if parts[:3]==['v3_new_world','modeling','intermediates']:
        return '/'.join(parts[:4])
    return '/'.join(parts[:min(3,len(parts)-1)]) or '(root)'


def classify(relative,root,suffix):
    p=relative.lower(); parts=set(p.split('/'))
    if '__pycache__' in parts or suffix in {'.pyc','.pyo','.nbc','.nbi'} or parts & {'.pytest_cache','.mypy_cache','.ruff_cache','.cache'}:
        return 'CACHE'
    if parts & {'.venv','venv','node_modules','site-packages','.python-packages'}:
        return 'ENVIRONMENT'
    if 'approved-construction' in p or '/approved_constructions/' in '/'+p:
        return 'APPROVED_CONSTRUCTION'
    if 'terrain-audit-' in p or '/evidence/au120/' in '/'+p or '/evidence/au121/' in '/'+p or '/evidence/au122/' in '/'+p:
        return 'AUDIT_MATERIAL'
    if '/obligations/' in '/'+p or '/profiles/' in '/'+p or p in {'readme.txt','agents.md'} or '/prompts/' in '/'+p:
        return 'RULE_CONTROL'
    if root=='FSTORE' and p.split('/')[0] in {'terrain','restart','releases'}:
        return 'PUBLISHED_RESTART'
    if any(x in p for x in ('boulder county hiking trails','/references/','/reference_bank/','/reference-bank/','/reference_library/','/sources/','/source_data/')):
        return 'REFERENCE'
    if any('/evidence/'+x+'/' in '/'+p for x in ('tf111','qr91','lv87','ad107','cd106')):
        return 'HISTORICAL_SOURCE' if suffix in CODE else 'REJECTED_EXPERIMENT'
    if '/evidence/' in '/'+p or '/intermediates/' in '/'+p or '/outputs/' in '/'+p:
        return 'HISTORICAL_SOURCE' if suffix in CODE else 'RUN_EVIDENCE'
    active='.claude/worktrees/obligations-registry/'
    if active in p:p=p.split(active,1)[1]
    if root=='PROJECT' and (p.startswith('chatgpt/world_model/') or p.startswith('v3_new_world/modeling/scripts/')):
        return 'CURRENT_LIBRARY_TEST' if suffix in CODE else 'RULE_CONTROL' if suffix in RECORD else 'UNRESOLVED_DATA'
    if suffix in DATA:return 'UNRESOLVED_DATA'
    return 'PROJECT_CONTEXT'


def main(a):
    assert declared.record()['declaration']['no_world_region']
    started=time.monotonic(); project=a.root.parents[2]
    roots=[('PROJECT',project),('FSTORE',Path('F:/LP-terrain'))]
    database=a.out/'SCAN.sqlite'; db=sqlite3.connect(database)
    db.execute('create table files(root text,path text,bytes integer,mtime_ns integer,kind text,category text,decision text,reason text,sha256 text,hash_basis text,grp text)')
    errors=[];excluded=[]; count=0; total=0; hash_bytes=0; last=started
    writer_path=a.out/'FILES.csv.gz'
    with gzip.open(writer_path,'wt',encoding='utf-8',newline='') as output:
        writer=csv.writer(output); writer.writerow(['root','path','bytes','mtime_ns','kind','category','decision','reason','sha256','hash_basis','group'])
        for root_name,base in roots:
            stack=[('',str(base))]
            while stack:
                relative,directory=stack.pop()
                try:
                    entries=list(os.scandir(longpath(directory)))
                except OSError as exc:
                    errors.append(dict(root=root_name,path=relative,error=str(exc)));continue
                for entry in entries:
                    rel=(relative+'/'+entry.name).lstrip('/'); absolute=os.path.join(directory,entry.name)
                    try:
                        info=entry.stat(follow_symlinks=False)
                        if entry.name=='.git' or stat.S_ISLNK(info.st_mode) or getattr(info,'st_file_attributes',0)&0x400:
                            excluded.append(dict(root=root_name,path=rel,reason='Git internals or link/reparse point, not followed'));continue
                        if entry.is_dir(follow_symlinks=False):
                            if Path(absolute)==a.out.parents[1]:
                                excluded.append(dict(root=root_name,path=rel,reason='This running audit output; recorded separately'));continue
                            stack.append((rel,absolute));continue
                        if not stat.S_ISREG(info.st_mode):
                            excluded.append(dict(root=root_name,path=rel,reason='Not a regular file'));continue
                        suffix=Path(entry.name).suffix.lower(); category=classify(rel,root_name,suffix)
                        decision,reason=RULES[category]
                        kind='code' if suffix in CODE else 'dataset' if suffix in DATA else 'record' if suffix in RECORD else 'other'
                        sha=''; basis='NOT_HASHED'
                        if kind=='code' and category not in {'ENVIRONMENT','CACHE'} and info.st_size<=1048576 and hash_bytes+info.st_size<=1073741824:
                            try:
                                with open(longpath(absolute),'rb') as stream:raw=stream.read()
                                if len(raw)!=info.st_size or os.stat(longpath(absolute)).st_mtime_ns!=info.st_mtime_ns:
                                    raise RuntimeError('File changed during source read')
                                sha=hashlib.sha256(raw).hexdigest();basis='FRESH_FULL_FILE';hash_bytes+=len(raw)
                            except (OSError,RuntimeError) as exc:
                                errors.append(dict(root=root_name,path=rel,error='source hash: '+str(exc)))
                        row=(root_name,rel,info.st_size,info.st_mtime_ns,kind,category,decision,reason,sha,basis,group(rel,root_name))
                        writer.writerow(row);db.execute('insert into files values(?,?,?,?,?,?,?,?,?,?,?)',row)
                        count+=1;total+=info.st_size
                    except OSError as exc:errors.append(dict(root=root_name,path=rel,error=str(exc)))
                if time.monotonic()-last>20:
                    db.commit();print('Scan',count,'files;',round(time.monotonic()-started,1),'s',flush=True);last=time.monotonic()
        db.commit()
    db.execute('create index identity on files(sha256)');db.execute('create index categories on files(category)');db.commit()
    groups=[]
    for row in db.execute('select category,decision,count(*),sum(bytes) from files group by category,decision order by sum(bytes) desc'):
        groups.append(dict(category=row[0],decision=row[1],files=row[2],bytes=row[3],reason=RULES[row[0]][1]))
    duplicates=[]
    for sha,copies,size in db.execute("select sha256,count(*),max(bytes) from files where sha256!='' group by sha256 having count(*)>1 order by count(*) desc"):
        locations=[dict(root=r,path=p) for r,p in db.execute('select root,path from files where sha256=?',(sha,))]
        duplicates.append(dict(sha256=sha,copies=copies,bytes_each=size,redundant_logical_bytes=(copies-1)*size,locations=locations,
            disposition='SOURCE_COMPACTION_REVIEW_ONLY',reason='Exact source copies; historical run pins and worktree consumers must survive compaction. No removal authorized.'))
    (a.out/'SOURCE-DUPLICATES.json').write_text(json.dumps(duplicates,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    with (a.out/'GROUPS.csv').open('w',encoding='utf-8',newline='') as stream:
        writer=csv.writer(stream);writer.writerow(['root','group','category','files','bytes','decision','reason'])
        for r,g,c,n,b in db.execute('select root,grp,category,count(*),sum(bytes) from files group by root,grp,category order by sum(bytes) desc'):
            writer.writerow([r,g,c,n,b,*RULES[c]])
    result=dict(status='SCAN_COMPLETE_WITH_EXPLICIT_EXCLUSIONS' if not errors else 'SCAN_FINISHED_WITH_GAPS',roots=[dict(name=n,path=str(p)) for n,p in roots],
        files=count,logical_bytes=total,categories=groups,errors=errors,exclusions=excluded,source_bytes_hashed=hash_bytes,
        exact_source_duplicate_groups=len(duplicates),exact_source_redundant_logical_bytes=sum(r['redundant_logical_bytes'] for r in duplicates),
        elapsed_seconds=time.monotonic()-started,all_enumerated_files_classified=True,
        classification_limit='Policy-based per-file retention triage, supplemented by prior semantic evidence and source review. Not scientific validation or proof of no dynamic/manual consumers.',
        duplicate_limit='Fresh full hashes for non-environment code <=1 MiB, within a 1 GiB aggregate read bound. Large data not hash-swept; only explicitly verified D04 data duplicates are certified.',
        cells_decoded=0,removed_files=[],model_imports=False)
    (a.out/'SCAN.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    db.close();print(json.dumps(dict(files=count,logical_bytes=total,errors=len(errors),exclusions=len(excluded),elapsed_seconds=result['elapsed_seconds'])),flush=True)


if __name__=='__main__':dispatch(main)
