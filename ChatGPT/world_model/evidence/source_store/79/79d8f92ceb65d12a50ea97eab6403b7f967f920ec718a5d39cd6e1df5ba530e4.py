"""Bounded metadata replay with exact parsed-byte identities and operation logging."""
import ast
import ctypes
from ctypes import wintypes
import hashlib
import json
from pathlib import Path
import sys
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report,profile):
    cfg=load_json(profile)
    for value in cfg['inputs'].values():bound(value)
    inventory=load_json(bound(cfg['inputs']['metadata_inventory']))
    catalogue=load_json(bound(cfg['inputs']['preservation']))
    assert catalogue['passed'] and not catalogue['failures']
    kernel=ctypes.WinDLL('kernel32',use_last_error=True)
    kernel.GetCurrentProcess.restype=wintypes.HANDLE
    kernel.GetProcessAffinityMask.argtypes=[wintypes.HANDLE,ctypes.POINTER(ctypes.c_size_t),ctypes.POINTER(ctypes.c_size_t)]
    process_mask=ctypes.c_size_t();system_mask=ctypes.c_size_t()
    if not kernel.GetProcessAffinityMask(kernel.GetCurrentProcess(),ctypes.byref(process_mask),ctypes.byref(system_mask)):
        raise ctypes.WinError(ctypes.get_last_error())
    checks=dict(affinity_within_approved_four_slots=0<process_mask.value.bit_count()<=4,
                bytecode_writes_disabled=bool(sys.dont_write_bytecode),
                new_import_prefix_absent=sys.pycache_prefix is not None and not Path(sys.pycache_prefix).exists())
    decoder=json.JSONDecoder();decoder.parse_string=json.decoder.py_scanstring
    decoder.scan_once=json.scanner.py_make_scanner(decoder)
    rows=[];assets=0;py_count=0;json_count=0;forensic_checked=0
    incident=load_json(bound(cfg['inputs']['interruption']))
    damaged={v['identity']['path']:v['identity'] for v in incident['zero_filled_files']}
    assert len(damaged)==3
    log_path=report.parent/'metadata_operations.jsonl'
    with log_path.open('x',encoding='utf-8') as log:
        def event(stage,identity):
            log.write(json.dumps(dict(stage=stage,file=identity),ensure_ascii=True)+'\n');log.flush()
        for value in [*catalogue['assets'],*catalogue['original_inputs']]:
            event('before_asset_hash',value);bound(value);assets+=1
        for value in inventory['files']:
            event('before_metadata_read',value)
            path=bound(value);raw=path.read_bytes();identity=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
            assert identity=={key:value[key] for key in ('bytes','sha256')},value['path']
            if value['path'] in damaged:
                assert value==damaged[value['path']] and raw and not any(raw)
                event('retained_zero_filled_setup_verified_without_JSON_interpretation',value)
                forensic_checked+=1
            elif path.suffix=='.json':
                text=raw.decode('utf-8-sig')
                event('before_standard_json_decoder',value);standard=json.loads(text)
                event('before_python_json_scanner',value);independent=decoder.decode(text)
                assert standard==independent,value['path']
                json_count+=1
            elif path.suffix=='.py':
                event('before_python_AST_parse',value);ast.parse(raw.decode('utf-8-sig'),filename=value['path']);py_count+=1
            bound(value);rows.append(value);event('file_complete',value)
    checks.update(all_forensic_setup_exact=forensic_checked==len(damaged),all_catalogued_assets_exact=assets==len(catalogue['assets'])+len(catalogue['original_inputs']),
        every_inventory_file_verified=len(rows)==len(inventory['files']),
        original_held_contract=load_json(bound(cfg['inputs']['held_contract']))['runtime_hold_v101']['metadata_delivery_completed'] is False,
        all_input_source_bytes_still_exact=all(file_identity(ROOT/r['path'])=={key:r[key] for key in ('bytes','sha256')} for r in cfg['inputs'].values()))
    runtime={name:dict(source=str(Path(module.__file__)),source_identity=file_identity(Path(module.__file__)),
                      cache_path=getattr(module,'__cached__',None)) for name,module in (('json',json),('decoder',json.decoder),('scanner',json.scanner))}
    dest=report.parent/'CARRAND_METADATA_RUNTIME_DIAGNOSTIC_v2.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],files_verified=rows,
        asset_count=len(catalogue['assets']),original_inputs=len(catalogue['original_inputs']),
        metadata_files=len(rows),json_files=json_count,python_sources=py_count,retained_malformed_setup_count=forensic_checked,
        process_affinity_mask=process_mask.value,system_affinity_mask=system_mask.value,python=sys.version,
        pycache_prefix=sys.pycache_prefix,json_runtime=runtime,
        operation_log=dict(path=log_path.relative_to(ROOT).as_posix(),**file_identity(log_path)),
        native_fault_root_cause_established=False,installed_runtime_changed=False,numerical_terrain_rerun=False,
        scope='One fresh owned bounded diagnostic. Replays all saved asset hashes and both standard and pure-Python JSON decoding over the exact metadata corpus, plus source AST parsing, with before-operation identities flushed for fault localization. JSON modules were loaded by the launcher before its fresh heavy-import prefix; no claim that their existing caches were bypassed. A passing run permits assessment of this execution route, not certification of host stability or native-fault root cause.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
