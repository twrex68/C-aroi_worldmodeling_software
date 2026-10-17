"""Bounded streaming preservation audit after the retained PowerShell crash.

Preserves the prior catalogue and adds only producer-bound fresh assets. Logs
each operation before reading; never treats this as a host-stability proof.
"""
import hashlib
import json
import time
from collections import Counter
from datetime import datetime,timezone
from pathlib import Path
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound

EXTENSIONS={'.npy','.npz','.bin','.png','.jpg','.jpeg'}


def worker(report,profile):
    started=time.monotonic();cfg=load_json(profile)
    for ref in cfg['inputs'].values():bound(ref)
    previous=load_json(bound(cfg['inputs']['preservation']))
    inventory=load_json(bound(cfg['inputs']['metadata_inventory']))
    proof=load_json(bound(cfg['inputs']['terminal_growth']))
    assert previous['passed'] and not previous['failures'] and proof['passed']
    evidence=ROOT/'ChatGPT/world_model/evidence'
    prior={row['path']:row for row in previous['assets']};bindings={};binding_sources={}
    incident=load_json(bound(cfg['inputs']['interruption']))
    malformed={row['identity']['path'] for row in incident['zero_filled_files']}
    decoder=json.JSONDecoder();decoder.parse_string=json.decoder.py_scanstring
    decoder.scan_once=json.scanner.py_make_scanner(decoder)
    log_path=report.parent/'preservation_operations.jsonl'
    failures=[];assets=[];originals=[];counts=Counter();total_bytes=0
    with log_path.open('x',encoding='utf-8') as log:
        def event(stage,path):
            log.write(json.dumps(dict(stage=stage,path=str(path)),ensure_ascii=True)+'\n');log.flush()
        def identity(path):
            event('before_streaming_hash',path.relative_to(ROOT).as_posix())
            before=path.stat();digest=hashlib.sha256()
            with path.open('rb') as stream:
                while chunk:=stream.read(1024*1024):digest.update(chunk)
            after=path.stat()
            assert (before.st_size,before.st_mtime_ns)==(after.st_size,after.st_mtime_ns),'Changed during audit: '+str(path)
            return dict(bytes=after.st_size,sha256=digest.hexdigest())
        def collect(value,directory,origin):
            if isinstance(value,list):
                for item in value:collect(item,directory,origin)
            elif isinstance(value,dict):
                if isinstance(value.get('path'),str) and isinstance(value.get('sha256'),str) and 'bytes' in value:
                    given=Path(value['path']);path=given if given.is_absolute() else ROOT/given
                    if not path.exists() and not given.is_absolute():path=directory/given
                    path=path.resolve()
                    if path.suffix.lower() in EXTENSIONS and path.is_relative_to(evidence):
                        rel=path.relative_to(ROOT).as_posix();ref=dict(path=rel,sha256=value['sha256'],bytes=value['bytes'])
                        if rel in bindings and ref!=bindings[rel]:raise ValueError('Conflicting producer bindings: '+rel)
                        bindings[rel]=ref;binding_sources.setdefault(rel,[]).append(origin)
                for child in value.values():collect(child,directory,origin)
        for row in inventory['files']:
            if row['path'] in malformed or Path(row['path']).suffix.lower()!='.json':continue
            path=bound(row);event('before_metadata_parse',row['path'])
            collect(decoder.decode(path.read_text(encoding='utf-8-sig')),path.parent,row['path'])
        for path in sorted(evidence.rglob('*')):
            if not path.is_file() or path.suffix.lower() not in EXTENSIONS:continue
            rel=path.relative_to(ROOT).as_posix();current=identity(path)
            expected=prior.get(rel,bindings.get(rel));ok=expected is not None and all(current[k]==expected[k] for k in ('sha256','bytes'))
            if not ok:failures.append(dict(path=rel,issue='Missing producer/prior binding' if expected is None else 'Recorded bytes differ'))
            assets.append(dict(path=rel,**current,existing_binding_matches=ok,
                metadata_scope='Streaming hash/length only; no new array-header or numerical semantic claim.'))
            counts[path.suffix.lower()]+=1;total_bytes+=current['bytes']
        seen={row['path'] for row in assets}
        for rel in prior:
            if rel not in seen:failures.append(dict(path=rel,issue='Previously retained file missing'))
        for row in previous['original_inputs']:
            current=identity(ROOT/row['path']);ok=all(current[k]==row[k] for k in ('sha256','bytes'))
            originals.append(dict(name=row['name'],path=row['path'],**current,passed=ok,expected_sha256=row['sha256']))
            if not ok:failures.append(dict(path=row['path'],issue='Original input changed'))
    generation=cfg['catalogue_version'];assert isinstance(generation,int) and generation>57
    dest=report.parent/('CARRAND_DATA_PRESERVATION_v%d.json'%generation)
    new=[row['path'] for row in assets if row['path'] not in prior]
    value=dict(schema='carrand-data-preservation-audit-v3-bounded',written_utc=datetime.now(timezone.utc).isoformat(),
        passed=not failures,scope='All saved array/checkpoint/image assets under world_model/evidence, plus the same original inputs; bounded Python streaming hashes after a verified successful terminal growth receipt.',
        previous_catalogue=cfg['inputs']['preservation'],producer=cfg['worker_source'],inputs=cfg['inputs'],
        summary=dict(asset_count=len(assets),array_containers=counts['.npy']+counts['.npz'],checkpoint_blobs=counts['.bin'],
            extension_counts=dict(counts),bytes=total_bytes,matching_existing_binding=sum(r['existing_binding_matches'] for r in assets),
            prior_assets_checked=len(prior),original_inputs_checked=len(originals)),assets=assets,original_inputs=originals,failures=failures,
        new_asset_binding_sources={path:binding_sources.get(path,[]) for path in new},seconds=time.monotonic()-started,
        operation_log=dict(path=log_path.relative_to(ROOT).as_posix(),**file_identity(log_path)),
        limitations=['Integrity verification, not an independent backup.','Hashes and lengths only; no new header or numerical semantic inspection.',
            'Older world archives and external libraries not re-audited.','The access violation has no established root cause; this audit does not certify host stability.'])
    write_new_json(dest,value)
    write_new_json(report,dict(passed=not failures,control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
