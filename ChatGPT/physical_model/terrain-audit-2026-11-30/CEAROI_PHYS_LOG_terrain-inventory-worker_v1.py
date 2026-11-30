"""Read-only file/source/header inventory. Never decode terrain cell values."""
import ast
import collections
import csv
import hashlib
import io
import json
import os
import re
import time
import tokenize
import zipfile
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from world_model.obligations import declared, epoch
from world_model.evidence.wa33.common import dispatch
from world_model.safe_io import file_identity


SKIP = {'.git', '.venv', 'venv', 'node_modules', '__pycache__', 'site-packages',
        '.pytest_cache', '.mypy_cache', '.ruff_cache'}
CODE = {'.py', '.ps1', '.r', '.jl', '.sh', '.cmd', '.bat', '.js', '.ts', '.cs'}
DATA = {'.tif', '.tiff', '.vrt', '.npy', '.npz', '.nc', '.asc', '.img', '.grd',
        '.hgt', '.gtx', '.gpkg', '.shp', '.geojson', '.gpx', '.las', '.laz'}
WORDS = re.compile(r'terrain|topograph|elev|erosion|erod|fjord|bathy|coast|hydro|river|valley|canyon|mountain|ridge|landform|plain|g9_|l[0-8]_', re.I)


def name(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return name(node.value)+'.'+node.attr
    return type(node).__name__


def code_facts(raw, suffix):
    if suffix == '.py':
        encoding, _ = tokenize.detect_encoding(io.BytesIO(raw).readline)
        text = raw.decode(encoding)
    else:
        text = raw.decode('utf-16' if raw.startswith((b'\xff\xfe', b'\xfe\xff')) else 'utf-8-sig', errors='replace')
    base = dict(lines=len(text.splitlines()), byte_read=True, semantic_review='PENDING',
                claim_not_verified=text[:800] if suffix != '.py' else None)
    if suffix != '.py':
        base['functions'] = re.findall(r'(?im)^\s*(?:function|def|class)\s+([\w-]+)', text)[:200]
        base['versioned_fields'] = sorted(set(re.findall(r'\b(?:g9_|l[0-8]_)[\w.-]+', text)))[:150]
        return base
    if len(raw) > 5*1024*1024:
        return dict(base, parse_status='TOO_LARGE_FOR_BOUNDED_AST', review_debt=True)
    try:
        tree = ast.parse(text)
    except (SyntaxError, ValueError) as exc:
        return dict(base, parse_status='PARSE_ERROR', error=str(exc), review_debt=True)
    base['claim_not_verified'] = (ast.get_docstring(tree) or '')[:1000]
    lines = text.splitlines()
    functions, calls, imports, literals, io_calls = [], set(), set(), set(), []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            functions.append(dict(name=node.name, line=node.lineno, end=getattr(node, 'end_lineno', None)))
        elif isinstance(node, ast.Import):
            imports.update(n.name for n in node.names)
        elif isinstance(node, ast.ImportFrom):
            imports.add(str(node.module))
        elif isinstance(node, ast.Call):
            called = name(node.func)
            calls.add(called)
            if re.search(r'load|save|open|read|write|dump|publish|replace|rename', called, re.I):
                io_calls.append(dict(call=called, line=node.lineno,
                    code='\n'.join(lines[node.lineno-1:node.lineno+2])[:240]))
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            value = node.value
            if len(value) < 250 and '://' not in value and re.search(r'\.(?:npy|npz|tif|vrt|nc|json|csv|md)$|\bg9_|\bl[0-8]_', value):
                literals.add(value)
    base.update(parse_status='PARSED', functions=functions, calls=sorted(calls), imports=sorted(imports),
                field_path_literals=sorted(literals), io_calls=io_calls,
                automatic_facts_are_not_semantic_classification=True)
    return base


def npy_header(stream):
    version = np.lib.format.read_magic(stream)
    if version == (1, 0):
        shape, fortran, dtype = np.lib.format.read_array_header_1_0(stream)
    else:
        shape, fortran, dtype = np.lib.format.read_array_header_2_0(stream)
    return dict(shape=list(shape), dtype=str(dtype), fortran=bool(fortran), cells_not_decoded=True)


def data_header(path):
    suffix = path.suffix.lower()
    if suffix == '.npy':
        with path.open('rb') as stream:
            return npy_header(stream)
    if suffix == '.npz':
        members = {}
        with zipfile.ZipFile(path) as archive:
            for item in archive.infolist():
                if item.filename.endswith('.npy'):
                    with archive.open(item) as stream:
                        members[item.filename] = npy_header(stream)
        return dict(members=members, cells_not_decoded=True)
    if suffix == '.vrt':
        root = ET.parse(path).getroot()
        return dict(shape=[root.get('rasterYSize'), root.get('rasterXSize')],
            crs=root.findtext('SRS'), geotransform=root.findtext('GeoTransform'),
            source_paths=[n.text for n in root.iter('SourceFilename')],
            cells_not_decoded=True, source_datasets_not_opened=True)
    if suffix in {'.tif', '.tiff', '.img', '.asc', '.nc', '.grd'}:
        import rasterio
        with rasterio.open(path) as ds:
            return dict(shape=[ds.height, ds.width], bands=ds.count, dtypes=list(ds.dtypes),
                crs=str(ds.crs), transform=list(ds.transform), nodata=ds.nodata,
                descriptions=list(ds.descriptions), units=list(ds.units),
                grid_spacing_in_declared_crs=list(ds.res), cells_not_decoded=True,
                effective_resolution='UNASSESSED, spacing alone is not effective resolution')
    return dict(header_status='FORMAT_REQUIRES_FOLLOWUP', cells_not_decoded=True)


def main(a):
    assert declared.record()['declaration']['no_world_region']
    epoch.bridge()
    main_root = Path(os.environ['CEAROI_ROOT'])
    roots = [('PROJECT', main_root), ('FSTORE', Path('F:/LP-terrain'))]
    started = time.perf_counter()
    resume_path = a.out.parents[1]/'INVENTORY_RESUME.json'
    prior_jobs = json.loads(resume_path.read_text(encoding='utf-8-sig'))['jobs'] if resume_path.exists() else []
    visited = set()
    for job in prior_jobs:
        previous = a.out.parents[1]/job/'out/CEAROI_PHYS_LOG_file-inventory_v1.csv'
        with previous.open(encoding='utf-8', newline='') as stream:
            for row in csv.DictReader(stream):
                if all(row.get(k) is not None for k in ('root','path','bytes','kind','modified_utc','terrain_hint')):
                    visited.add((row['root'], row['path']))
    errors, excluded = [], []
    facts, groups, counts = {}, collections.defaultdict(list), collections.Counter()
    heartbeat = 0.
    paths = {key: a.out/('CEAROI_PHYS_LOG_'+key+'_v1.'+extension) for key, extension in
             [('file-inventory','csv'), ('code-inventory','jsonl'), ('data-headers','jsonl')]}
    with paths['file-inventory'].open('w', encoding='utf-8', newline='') as files, \
         paths['code-inventory'].open('w', encoding='utf-8') as codes, \
         paths['data-headers'].open('w', encoding='utf-8') as datasets:
        writer = csv.DictWriter(files, fieldnames=['root','path','bytes','modified_utc','kind','sha256','terrain_hint'])
        writer.writeheader()
        for root_name, root in roots:
            def error(exc):
                errors.append(dict(path=str(exc.filename), error=str(exc)))
            for directory, dirs, names in os.walk(root, onerror=error, followlinks=False):
                current = Path(directory)
                relative_dir = current.relative_to(root).as_posix()
                for child in list(dirs):
                    target = current/child
                    if (child in SKIP or target.is_symlink() or
                        (root_name == 'FSTORE' and relative_dir == 'ChatGPT/world_model/evidence' and child == 'au120') or
                        (root_name == 'PROJECT' and current.name == 'physical_model' and child == 'terrain-audit-2026-11-30')):
                        dirs.remove(child)
                        excluded.append(dict(path=str(target), reason='dependency/cache, symbolic link, or this audit working output'))
                for leaf in names:
                    path = current/leaf
                    try:
                        relative = path.relative_to(root).as_posix()
                        if (root_name, relative) in visited:
                            continue
                        now = time.perf_counter()
                        if now-heartbeat > 1.:
                            (a.out/'CEAROI_PHYS_LOG_inventory-progress_v1.json').write_text(json.dumps(
                                dict(path=str(path), counts=dict(counts), elapsed_seconds=now-started), indent=2)+'\n')
                            files.flush(); codes.flush(); datasets.flush()
                            heartbeat = now
                        stat = path.stat()
                        suffix = path.suffix.lower()
                        hint = bool(WORDS.search(relative))
                        kind = 'code' if suffix in CODE else 'dataset' if suffix in DATA else 'record' if suffix in {'.md','.txt','.json','.jsonl','.csv','.yaml','.yml'} else 'other'
                        row = dict(root=root_name, path=relative, bytes=stat.st_size,
                            modified_utc=datetime.fromtimestamp(stat.st_mtime, timezone.utc).isoformat(),
                            kind=kind, sha256='', terrain_hint=hint)
                        if kind == 'code':
                            raw = path.read_bytes()
                            digest = hashlib.sha256(raw).hexdigest()
                            row['sha256'] = digest
                            groups[digest].append(root_name+':'+relative)
                            if digest not in facts:
                                facts[digest] = code_facts(raw, suffix)
                                codes.write(json.dumps(dict(representative_root=root_name, representative_path=relative, sha256=digest,
                                    facts=facts[digest]), ensure_ascii=False)+'\n')
                        elif kind == 'dataset':
                            try:
                                header = data_header(path)
                            except Exception as exc:
                                header = dict(header_status='ERROR', error=str(exc), cells_not_decoded=True)
                            datasets.write(json.dumps(dict(root=root_name, path=relative, bytes=stat.st_size,
                                header=header, lineage_status='UNASSESSED', v2_consistency='UNASSESSED'), ensure_ascii=False, default=str)+'\n')
                        writer.writerow(row)
                        counts[kind] += 1
                        counts['bytes'] += stat.st_size
                        if sum(counts[k] for k in ('code','dataset','record','other')) % 2000 == 0:
                            print(root_name, relative_dir, dict(counts), round(time.perf_counter()-started, 2), flush=True)
                    except Exception as exc:
                        errors.append(dict(path=str(path), error=str(exc)))
    group_path = a.out/'CEAROI_PHYS_LOG_source-groups_v1.csv'
    with group_path.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['sha256','copies','representative','all_locations'])
        for digest, locations in groups.items():
            writer.writerow([digest, len(locations), locations[0], json.dumps(locations, ensure_ascii=False)])
    summary = dict(roots=[dict(name=n, path=str(p)) for n,p in roots], active_worktree=str(a.root),
        counts=dict(counts), unique_code_identities=len(facts), elapsed_seconds=time.perf_counter()-started,
        prior_inventory_jobs=prior_jobs, previously_recorded_paths_skipped=len(visited),
        files={k:dict(path=str(p), **file_identity(p)) for k,p in paths.items()},
        source_groups=dict(path=str(group_path), **file_identity(group_path)),
        errors=errors, exclusions=excluded, cells_decoded=0,
        completeness='Enumerated accessible files in the declared roots, with explicit exclusions/errors. Semantic review and lineage reconciliation remain pending.')
    (a.out/'CEAROI_PHYS_LOG_inventory-summary_v1.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    dispatch(main)
