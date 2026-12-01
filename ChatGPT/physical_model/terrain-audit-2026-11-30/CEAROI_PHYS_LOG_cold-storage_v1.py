"""Verified, restorable cold custody for the author-approved historical sets.

One planner and one archive routine. Never delete before independent ZIP
readback. Protect tracked/current assets, source-only dependencies and live
files. No terrain-array interpretation and no recursive filesystem deletion.
"""
import collections
import ctypes
import hashlib
import json
import os
import re
import sqlite3
import stat
import subprocess
import time
from functools import lru_cache
from pathlib import Path
from types import SimpleNamespace
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED, ZIP_STORED
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

STORE=Path('F:/LP-terrain')
COLD=STORE/'cold-archives/terrain-20261201-ar01e'
COMPRESSED={'.npz','.zip','.gz','.png','.jpg','.jpeg','.tif','.tiff','.ods','.odt','.pdf','.laz'}
KEEP_ROUNDS={'fv30','fv31','fv32','rp118','rr46','fq48','fa33','fs34','jn21','lv18','lb19','lt18','lq18','lf20','ds21','dp20','hy17','hp17','rl17','sm17','config_store'}
F_HISTORY={'lv87','qr91','cd106','ad107','tf111','ph115','nh119','au120','au121','au122','ar30a','ar30b','ar01c','ar01d'}


def longpath(p):
    text=os.path.abspath(p)
    return text if text.startswith('\\\\?\\') else '\\\\?\\'+text


@lru_cache(maxsize=65536)
def canonical(p):
    return os.path.normcase(os.path.realpath(longpath(p)).removeprefix('\\\\?\\'))


def keypath(p):
    # Lexical lookup only. The actual source is resolved and boundary-checked
    # again before archiving and before pruning; no filesystem call per lookup.
    return os.path.normcase(os.path.abspath(p))


def safe_source(p,roots):
    absolute=os.path.normcase(os.path.abspath(p))
    if canonical(p)!=absolute or not any(absolute.startswith(os.path.normcase(str(r))+'\\') for r in roots.values()):
        raise ValueError('Unexpected link or source boundary: '+str(p))


def identity(p):
    h=hashlib.sha256();n=0
    with open(longpath(p),'rb') as stream:
        for block in iter(lambda:stream.read(1048576),b''):h.update(block);n+=len(block)
    return dict(bytes=n,sha256=h.hexdigest())


def available(p):
    kernel=ctypes.WinDLL('kernel32',use_last_error=True)
    kernel.CreateFileW.argtypes=[ctypes.c_wchar_p,ctypes.c_uint32,ctypes.c_uint32,ctypes.c_void_p,ctypes.c_uint32,ctypes.c_uint32,ctypes.c_void_p]
    kernel.CreateFileW.restype=ctypes.c_void_p;kernel.CloseHandle.argtypes=[ctypes.c_void_p]
    handle=kernel.CreateFileW(longpath(p),0x80000000,0,None,3,0,None)
    if handle in (None,ctypes.c_void_p(-1).value):return False
    kernel.CloseHandle(handle);return True


def prepare(a):
    main=a.root.parents[2];roots={'PROJECT':main,'FSTORE':STORE}
    protected={};prefixes={};metadata_bytes=0
    def protect(p,reason):
        protected[keypath(p)]=reason
    for checkout in (main,a.root):
        paths=subprocess.check_output(['git','ls-files','-z'],cwd=checkout).decode('utf-8').split('\0')
        for path in paths:
            if path:protect(checkout/path,'Tracked source/control/worktree content')
    # Current checkout remains intact, including pending edits and review files.
    prefixes[canonical(a.root)]='Current working checkout'
    other=main/'.claude/worktrees'
    prefixes[canonical(other)]='Other working-tree state'
    seeds=list((a.root/'ChatGPT/world_model/profiles').glob('*.json'))
    seeds+=list((a.root/'ChatGPT/world_model/profiles/worlds/cearoi').glob('*.json'))
    seeds += [a.root/'ChatGPT/world_model/obligations/REGISTRY.json',a.root/'ChatGPT/world_model/approved_constructions/lp_f3_v5.json',a.root/'ChatGPT/world_model/evidence/PRODUCTION_STORAGE.json']
    seen=set();queue=[(p,0) for p in seeds if p.is_file()]
    bases=(a.root,main,STORE,a.root/'ChatGPT',main/'ChatGPT',a.root/'ChatGPT/world_model',main/'ChatGPT/world_model')
    unresolved=[]
    while queue:
        p,depth=queue.pop();key=canonical(p)
        if key in seen:continue
        seen.add(key);protect(p,'Current configuration/control/reference closure')
        if any(word in p.name.lower() for word in ('rejected','retired')):continue
        try:
            size=os.stat(longpath(p)).st_size
            if depth>=6 or size>8*1024**2 or metadata_bytes+size>128*1024**2:
                prefixes[canonical(p.parent)]='Conservative hold at metadata boundary';unresolved.append(str(p));continue
            raw=Path(longpath(p)).read_text(encoding='utf-8-sig');metadata_bytes+=size
            # Inspect JSON string tokens only, not encoded numeric/world grids.
            strings=re.findall(r'"(?:[^"\\]|\\.)*"',raw)
            for token in strings:
                try:value=json.loads(token)
                except ValueError:continue
                if len(value)>1500 or '://' in value or not re.search(r'\.(?:json|npz|npy|bin|tif|tiff|csv|gpx|gtx|laz|las|geojson)$',value,re.I):continue
                rel=Path(value)
                choices=[rel] if rel.is_absolute() else [p.parent/rel]+[base/rel for base in bases]
                for target in choices:
                    try:
                        if not target.is_file():continue
                        c=canonical(target)
                        if not any(c.startswith(canonical(base)+'\\') for base in (main,STORE)):continue
                        protect(target,'Referenced current control/configuration/input')
                        if target.suffix.lower()=='.json':queue.append((target,depth+1))
                    except OSError:continue
        except (OSError,UnicodeError):
            prefixes[canonical(p.parent)]='Conservative hold at unreadable metadata';unresolved.append(str(p))
    # Critical measured banks and the latest native join are retained in place.
    for name in KEEP_ROUNDS:
        prefixes[canonical(main/'ChatGPT/world_model/evidence'/name)]='Current construction/reference/verification input'
    db=sqlite3.connect('file:F:/LP-terrain/ChatGPT/world_model/evidence/ar01c/scan_r1/out/SCAN.sqlite?mode=ro',uri=True)
    candidates=collections.defaultdict(list);counts=collections.Counter();protected_examples=[]
    f_bytes=db.execute("select sum(bytes) from files where root='FSTORE'").fetchone()[0]
    def held(path):
        c=keypath(path)
        if c in protected:return protected[c]
        return next((reason for prefix,reason in prefixes.items() if c==prefix or c.startswith(prefix+'\\')),None)
    for root,rel,size,mtime,category,kind in db.execute('select root,path,bytes,mtime_ns,category,kind from files'):
        source=roots[root]/Path(rel);cohort=None
        parts=rel.split('/');suffix=source.suffix.lower()
        if category=='CACHE' and suffix in {'.pyc','.pyo','.nbc','.nbi'}:
            if suffix in {'.pyc','.pyo'}:
                name=re.split(r'\.(?:cpython-|pypy)',source.stem)[0]
                py=source.parent.parent/(name+'.py') if source.parent.name=='__pycache__' else source.with_suffix('.py')
                if not py.is_file():counts['sourceless_bytecode_held']+=1;continue
            cohort='compiled-cache'
        elif root=='PROJECT' and rel.startswith('v3_new_world/modeling/intermediates/archive_s12_20260925/'):
            cohort='legacy-s12'
        elif root=='PROJECT' and rel.startswith('v3_new_world/modeling/intermediates/rf1/_work_uplift_field_202610') and source.name=='field.bin' and size>1000000000:
            cohort='legacy-uplift-work'
        elif root=='PROJECT' and rel.startswith('ChatGPT/world_model/evidence/'):
            name=parts[3] if len(parts)>3 else ''
            if name in KEEP_ROUNDS or any(k in name.lower() for k in ('reference','bank','source_import','native_source')):
                counts['reference_round_held']+=1;continue
            # Keep survey/reference rasters and general frame inputs available.
            if suffix in {'.tif','.tiff','.laz','.las','.gpx','.gtx','.nc'} or source.name.lower().startswith(('frame','dem','dtm','source','reference','control','mask','partition','lake','depth','bed')):
                counts['reference_or_control_hint_held']+=1;continue
            cohort='legacy-main-runs'
        elif root=='PROJECT' and rel.startswith('modeling/cearoi_model/_to_delete/'):
            cohort='legacy-retired-model'
        elif root=='FSTORE' and parts[:3]==['ChatGPT','world_model','evidence'] and len(parts)>3 and parts[3] in F_HISTORY:
            if parts[3]=='ph115' and any(x in parts for x in ('dependencies_r1','regression_r1','regression_r2')):
                counts['environment_or_oracle_held']+=1;continue
            cohort='closed-audit-data' if parts[3].startswith(('au','ar')) else 'retired-generators'
        if not cohort:continue
        if category=='ENVIRONMENT':counts['environment_held']+=1;continue
        try:
            reason=held(source)
            if reason:
                counts['protected_held']+=1
                if len(protected_examples)<80:protected_examples.append(dict(path=str(source),reason=reason))
                continue
            safe_source(source,roots);info=os.stat(longpath(source))
            if not stat.S_ISREG(info.st_mode) or (info.st_size,info.st_mtime_ns)!=(size,mtime):
                counts['changed_held']+=1;continue
        except (OSError,ValueError):counts['missing_or_link_held']+=1;continue
        candidates[cohort].append(dict(root=root,relative=rel,path=str(source),bytes=size,mtime_ns=mtime))
    db.close()
    COLD.mkdir(parents=True,exist_ok=True);parts=[]
    for cohort in ['compiled-cache','legacy-uplift-work','legacy-s12','legacy-main-runs','legacy-retired-model','retired-generators','closed-audit-data']:
        items=[];size=0
        for row in candidates[cohort]:
            if items and (size+row['bytes']>8*1024**3 or len(items)>=10000):
                parts.append(dict(cohort=cohort,items=items,bytes=size));items=[];size=0
            items.append(row);size+=row['bytes']
        if items:parts.append(dict(cohort=cohort,items=items,bytes=size))
    for i,part in enumerate(parts):part['job']='archive_r'+str(i+1)
    assert f_bytes+sum(r['bytes'] for group in candidates.values() for r in group if r['root']=='PROJECT')<10**12,'Project F allowance exceeded'
    plan=dict(schema='cold-retirement-plan-v1',authority=str(a.root/'ChatGPT/physical_model/terrain-audit-2026-11-30/CEAROI_PHYS_REF_cleanup-architecture-direction_v1.txt'),
        roots={k:str(v) for k,v in roots.items()},cold_root=str(COLD),parts=parts,
        cohorts={k:dict(files=len(v),bytes=sum(r['bytes'] for r in v)) for k,v in candidates.items()},
        retained_counts=dict(counts),protected_examples=protected_examples,metadata_bytes_inspected=metadata_bytes,
        metadata_boundary_holds=unresolved,tracked_and_control_paths_protected=len(protected),
        purpose='Cold custody of noncritical historical sets; current controls/reference/working source and uncertain dependencies remain live. Not permission to change terrain or erase unique history.')
    (a.out/'PLAN.json').write_text(json.dumps(plan,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps(dict(cohorts=plan['cohorts'],parts=len(parts),retained=counts,metadata_bytes=metadata_bytes)),flush=True)


def archive_part(a):
    round_root=a.out.parents[1]
    plan=json.loads((round_root/'prepare_r2/out/PLAN.json').read_bytes())
    n=int(a.out.parent.name.split('_r')[-1])-1;part=plan['parts'][n]
    roots={k:Path(v) for k,v in plan['roots'].items()}
    prefix=f'{n+1:04d}-{part["cohort"]}'
    dest=COLD/(prefix+'.zip');verified=COLD/(prefix+'.verified.json')
    records=[];held=[]
    if verified.exists():
        state=json.loads(verified.read_bytes());records=state['records']
        assert dest.stat().st_size==state['archive_bytes']
    else:
        assert not dest.exists(),'Do not overwrite a partial archive; diagnose first'
        with ZipFile(dest,'x',allowZip64=True,compression=ZIP_DEFLATED,compresslevel=1) as z:
            for row in part['items']:
                p=Path(row['path'])
                try:
                    safe_source(p,roots);info=os.stat(longpath(p))
                    if (info.st_size,info.st_mtime_ns)!=(row['bytes'],row['mtime_ns']) or not available(p):
                        held.append(dict(path=str(p),reason='Changed or in use'));continue
                except (OSError,ValueError) as exc:held.append(dict(path=str(p),reason=str(exc)));continue
                member=row['root']+'/'+row['relative'];zi=ZipInfo(member)
                zi.compress_type=ZIP_STORED if p.suffix.lower() in COMPRESSED else ZIP_DEFLATED
                zi._compresslevel=1;h=hashlib.sha256();size=0
                with open(longpath(p),'rb') as source,z.open(zi,'w',force_zip64=True) as target:
                    for block in iter(lambda:source.read(1048576),b''):target.write(block);h.update(block);size+=len(block)
                after=os.stat(longpath(p))
                assert size==row['bytes'] and after.st_mtime_ns==row['mtime_ns'],'Source changed during archive'
                records.append(dict(**row,member=member,sha256=h.hexdigest()))
                if len(records)%250==0:
                    (a.out/'PROGRESS.json').write_text(json.dumps(dict(phase='COPYING',files=len(records),planned_files=len(part['items']),logical_bytes=sum(r['bytes'] for r in records))))
            z.writestr('COLD-MANIFEST.json',json.dumps(dict(roots=plan['roots'],cohort=part['cohort'],records=records),ensure_ascii=False,indent=2))
    # Independent member readback is complete before any source is pruned.
    with ZipFile(dest) as z:
        for row in records:
            h=hashlib.sha256();size=0
            with z.open(row['member']) as stream:
                for block in iter(lambda:stream.read(1048576),b''):h.update(block);size+=len(block)
            assert (size,h.hexdigest())==(row['bytes'],row['sha256']),'Archive verification failed'
    state=dict(status='VERIFIED',archive=str(dest),archive_bytes=dest.stat().st_size,records=records,held=held,
        logical_member_digest=hashlib.sha256(json.dumps(records,sort_keys=True,ensure_ascii=False).encode()).hexdigest(),
        verification='Every member read back and SHA-256 matched to the source stream. ZIP CRC also checked during reading.')
    verified.write_text(json.dumps(state,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    pruned=[];kept=[]
    for row in records:
        p=Path(row['path'])
        try:
            safe_source(p,roots);info=os.stat(longpath(p))
            if (info.st_size,info.st_mtime_ns)!=(row['bytes'],row['mtime_ns']) or not available(p):
                kept.append(dict(path=str(p),reason='Changed or in use before prune'));continue
            os.unlink(longpath(p));pruned.append(row)
        except FileNotFoundError:kept.append(dict(path=str(p),reason='Already absent; archive retains original bytes'))
        except (OSError,ValueError) as exc:kept.append(dict(path=str(p),reason=str(exc)))
    result=dict(status='COMPLETE',cohort=part['cohort'],archive=str(dest),archive_bytes=dest.stat().st_size,
        verified_files=len(records),verified_logical_bytes=sum(r['bytes'] for r in records),
        pruned_files=len(pruned),pruned_logical_bytes=sum(r['bytes'] for r in pruned),held=held+kept,
        unique_historical_data_discarded=False,physical_reclamation='NOT_ATTRIBUTED')
    (a.out/'ARCHIVED.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    (COLD/(prefix+'.result.json')).write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps(result),flush=True)


def main(a):
    assert declared.record()['declaration']['no_world_region']
    if a.out.parent.name.startswith('prepare_'):prepare(a)
    elif a.out.parent.name.startswith('archive_'):archive_part(a)
    elif a.out.parent.name.startswith('fixture_'):fixture(a)
    else:raise ValueError('Unknown cold-storage job')


def restore_member(archive,member,root,destination_relative):
    """Restore one verified member without overwriting existing different data."""
    root=Path(root).resolve();relative=Path(destination_relative)
    if relative.is_absolute() or '..' in relative.parts:raise ValueError('Unsafe restore path')
    destination=root/relative
    if not destination.resolve().is_relative_to(root):raise ValueError('Restore escapes named root')
    with ZipFile(archive) as z:
        manifest=json.loads(z.read('COLD-MANIFEST.json'))
        row=next(r for r in manifest['records'] if r['member']==member)
        if destination.exists():
            if identity(destination)!={k:row[k] for k in ('bytes','sha256')}:raise ValueError('Different existing destination')
            return destination
        destination.parent.mkdir(parents=True,exist_ok=True)
        temp=destination.with_name(destination.name+'.cold-restore-partial')
        h=hashlib.sha256();size=0
        try:
            with temp.open('xb') as target,z.open(member) as source:
                for block in iter(lambda:source.read(1048576),b''):target.write(block);h.update(block);size+=len(block)
            if (size,h.hexdigest())!=(row['bytes'],row['sha256']):raise ValueError('Restore hash mismatch')
            # rename, rather than replace: an intervening destination must refuse.
            temp.rename(destination)
            os.utime(destination,ns=(row['mtime_ns'],row['mtime_ns']))
        except Exception:
            if temp.exists():temp.unlink()
            raise
    return destination


def fixture(a):
    global COLD
    COLD=a.work/'cold';COLD.mkdir()
    source=a.work/'source';source.mkdir()
    rows=[]
    for name,data in [('plain.txt',b'cold custody\n'*100),('array.npz',bytes(range(256))*20)]:
        p=source/name;p.write_bytes(data);s=p.stat()
        rows.append(dict(root='PROJECT',relative=name,path=str(p),bytes=s.st_size,mtime_ns=s.st_mtime_ns))
    round_root=a.work/'round';prepared=round_root/'prepare_r2/out';prepared.mkdir(parents=True)
    (prepared/'PLAN.json').write_text(json.dumps(dict(roots={'PROJECT':str(source)},parts=[dict(cohort='fixture',items=rows)])))
    output=round_root/'archive_r1/out';output.mkdir(parents=True)
    archive_part(SimpleNamespace(out=output))
    assert not any(source.iterdir())
    archive=COLD/'0001-fixture.zip'
    for row in rows:
        restore_member(archive,'PROJECT/'+row['relative'],source,row['relative'])
    assert (source/'plain.txt').read_bytes()==b'cold custody\n'*100
    assert (source/'array.npz').read_bytes()==bytes(range(256))*20
    (source/'plain.txt').write_bytes(b'different')
    for relative in ('plain.txt','../outside.txt'):
        try:restore_member(archive,'PROJECT/plain.txt',source,relative)
        except ValueError:pass
        else:raise AssertionError('Unsafe/different restore allowed')
    (a.out/'FIXTURE.json').write_text(json.dumps(dict(status='PASS',checks=['archive/member readback before prune','restore original bytes','refuse different existing file','refuse path traversal'])))
    print('Cold-custody manufactured fixture PASS',flush=True)


if __name__=='__main__':
    import sys
    if '--restore' in sys.argv:
        import argparse
        parser=argparse.ArgumentParser(description='Restore one cold member, refusing a different existing destination.')
        parser.add_argument('--restore',type=Path,required=True,help='ZIP archive')
        parser.add_argument('--member',required=True)
        parser.add_argument('--destination-root',type=Path,required=True)
        parser.add_argument('--relative',required=True)
        args=parser.parse_args()
        print(restore_member(args.restore,args.member,args.destination_root,args.relative))
    else:dispatch(main)
