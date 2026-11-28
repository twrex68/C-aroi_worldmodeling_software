"""Deduplicate stopped gate reports or losslessly archive completed large JSON reports."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'ChatGPT'))
from world_model.evidence_retention import retained_bytes,retained_json

def compact(folder,archive_checks=False,keep_checks=(),archive_builds=False,dedupe_sources=False,compress_gates=False):
    folder=Path(folder).resolve()
    if (folder/'checkpoint/CHECKPOINT.json').exists():
        raise ValueError('Closed evidence is immutable')
    control=json.loads((folder/'CONTROL.json').read_bytes())
    for job in control['jobs']:
        result=json.loads((folder/(job['id']+'_owner.result.json')).read_bytes())
        if result['accounting']['active_processes']!=0:
            raise ValueError('A numerical owner is active')
    index=folder/'REPORT_ALIASES.json'
    doc=json.loads(index.read_bytes()) if index.exists() else dict(
        scope='Lossless retirement of identical or compressed completed reports. Starts, results, source snapshots and failures stay unchanged.',
        aliases={})
    groups={}
    for file in sorted(folder.glob('*_owner.obligations.json')):
        data=file.read_bytes();digest=hashlib.sha256(data).hexdigest()
        groups.setdefault(digest,[]).append(file)
    retire=[]
    protected={folder/value['retained'] for value in doc['aliases'].values()}
    def alias(file,target,data,encoding='raw'):
        key=file.relative_to(folder).as_posix()
        doc['aliases'][key]=dict(retained=target.relative_to(folder).as_posix(),encoding=encoding,
            sha256=hashlib.sha256(data).hexdigest(),bytes=len(data))
        retire.append(file)
    for digest,files in groups.items():
        first=next((p for p in files if p in protected),files[0]);data=first.read_bytes()
        for file in files:
            if file==first or file in protected:
                continue
            assert file.read_bytes()==data
            alias(file,first,data)
    canon={digest:files[0] for digest,files in groups.items()}
    for file in folder.glob('*_precheck.obligations.json'):
        data=file.read_bytes();target=canon.get(hashlib.sha256(data).hexdigest())
        if target is not None:
            assert target.read_bytes()==data
            alias(file,target,data)
    if dedupe_sources:
        copies={}
        for job in control['jobs']:
            file=folder/(job['id']+'_source.py')
            if file.exists():
                data=file.read_bytes()
                copies.setdefault(hashlib.sha256(data).hexdigest(),[]).append(file)
        for files in copies.values():
            first=next((p for p in files if p in protected),files[0]);data=first.read_bytes()
            for file in files:
                if file!=first and file not in protected:
                    assert file.read_bytes()==data
                    alias(file,first,data)
    if archive_checks:
        checks=sorted(folder.glob('check_r*/out/CHECK.json'),key=lambda p:int(p.parents[1].name.split('_r')[1]))
        for file in checks[:-2]:
            if int(file.parents[1].name.split('_r')[1]) in keep_checks:
                continue
            data=file.read_bytes()
            if len(data)<65536:
                continue
            archive=folder/'archived-reports'/(hashlib.sha256(data).hexdigest()+'.json.gz')
            archive.parent.mkdir(exist_ok=True)
            if not archive.exists():
                archive.write_bytes(gzip.compress(data,mtime=0))
            assert gzip.decompress(archive.read_bytes())==data
            alias(file,archive,data,'gzip')
    if archive_builds:
        builds=sorted(folder.glob('regional_r*/out/BUILT.json'),key=lambda p:int(p.parents[1].name.split('_r')[1]))
        for file in builds[:-2]:
            number=int(file.parents[1].name.split('_r')[1])
            try:
                checked=retained_json(folder/f'check_r{number}/out/CHECK.json')
                stopped=json.loads((folder/f'check_r{number}_owner.result.json').read_bytes())
            except FileNotFoundError:
                continue
            if checked.get('status')!='PASS' or stopped['exit_code']!=0 or stopped['accounting']['active_processes']!=0:
                continue
            data=file.read_bytes()
            archive=folder/'archived-reports'/(hashlib.sha256(data).hexdigest()+'.json.gz')
            archive.parent.mkdir(exist_ok=True)
            if not archive.exists():archive.write_bytes(gzip.compress(data,mtime=0))
            assert gzip.decompress(archive.read_bytes())==data
            alias(file,archive,data,'gzip')
    if compress_gates:
        for file in folder.glob('*_owner.obligations.json'):
            if file in retire:
                continue
            data=file.read_bytes();digest=hashlib.sha256(data).hexdigest()
            archive=folder/'archived-reports'/(digest+'.json.gz')
            archive.parent.mkdir(exist_ok=True)
            if not archive.exists():archive.write_bytes(gzip.compress(data,mtime=0))
            assert gzip.decompress(archive.read_bytes())==data
            alias(file,archive,data,'gzip')
            for value in doc['aliases'].values():
                if value['sha256']==digest and value['bytes']==len(data):
                    value.update(retained=archive.relative_to(folder).as_posix(),encoding='gzip')
    tmp=index.with_suffix('.tmp')
    tmp.write_text(json.dumps(doc,indent=2)+'\n',encoding='utf-8')
    tmp.replace(index)
    retired=0
    for file in retire:
        original=file.read_bytes();file.unlink()
        assert retained_bytes(file)==original
        retired+=len(original)
    # Validate every old and new alias after retirement, including repeated compactions.
    for key in doc['aliases']:
        retained_bytes(folder/key)
    return dict(files_retired=len(retire),logical_bytes_retired=retired,aliases=len(doc['aliases']))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('round')
    parser.add_argument('--archive-checks',action='store_true')
    parser.add_argument('--keep-checks',type=int,nargs='*',default=[])
    parser.add_argument('--archive-builds',action='store_true')
    parser.add_argument('--dedupe-sources',action='store_true')
    parser.add_argument('--compress-gates',action='store_true')
    args=parser.parse_args()
    if not args.round.isalnum():
        raise ValueError('Named evidence round required')
    print(json.dumps(compact(ROOT/'ChatGPT/world_model/evidence'/args.round,args.archive_checks,args.keep_checks,args.archive_builds,args.dedupe_sources,args.compress_gates)))
