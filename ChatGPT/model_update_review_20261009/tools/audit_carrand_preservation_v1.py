"""Read-only streaming inventory of saved assets; publish a new audit catalogue.

No terrain arrays are loaded, edited, moved or removed. An optional prior
catalogue makes deletion or byte changes to retained files fail the audit.
"""
import argparse
import ast
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import struct
import time
import zipfile

ROOT = Path(__file__).resolve().parents[3]
PACKAGE = ROOT / 'ChatGPT/world_model'


def read(path):
    return json.loads(path.read_bytes().decode('utf-8'))


def identity(path):
    h = hashlib.sha256()
    before = path.stat()
    with path.open('rb') as f:
        while block := f.read(1048576):
            h.update(block)
    after = path.stat()
    if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
        raise ValueError('File changed during audit: ' + str(path))
    return dict(bytes=after.st_size, sha256=h.hexdigest())


def refs(obj):
    if isinstance(obj, dict):
        if isinstance(obj.get('path'), str) and isinstance(obj.get('sha256'), str):
            yield obj
        for value in obj.values():
            yield from refs(value)
    elif isinstance(obj, list):
        for value in obj:
            yield from refs(value)


def header(stream):
    if stream.read(6) != b'\x93NUMPY':
        raise ValueError('Not a NumPy header')
    major, minor = stream.read(2)
    if major not in (1, 2, 3):
        raise ValueError('Unsupported NumPy version')
    length = struct.unpack('<H' if major == 1 else '<I', stream.read(2 if major == 1 else 4))[0]
    if length > 65536:
        raise ValueError('Oversized NumPy header')
    data = ast.literal_eval(stream.read(length).decode('utf-8' if major == 3 else 'latin1'))
    return dict(shape=list(data['shape']), dtype=data['descr'], fortran_order=data['fortran_order'])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--report', type=Path, required=True)
    ap.add_argument('--previous', type=Path)
    args = ap.parse_args()
    if args.report.exists():
        ap.error('Fresh catalogue required')
    started = time.monotonic()
    suffixes = {'.npy', '.npz', '.bin', '.png', '.jpg', '.jpeg'}
    paths = sorted(p for p in (PACKAGE/'evidence').rglob('*') if p.is_file() and p.suffix.lower() in suffixes)
    selected = set(paths)
    bindings = defaultdict(list)
    documents = 0
    for directory in (PACKAGE/'evidence', PACKAGE/'profiles'):
        for source in sorted(directory.rglob('*.json')):
            if source.stat().st_size > 10 * 1048576:
                continue
            data = read(source)
            documents += 1
            for ref in refs(data):
                path = Path(ref['path'])
                target = path if path.is_absolute() else ROOT/path
                if not target.exists():
                    target = source.parent/path
                target = target.resolve()
                if target in selected:
                    bindings[target].append((source.relative_to(ROOT).as_posix(), ref['sha256']))
    rows = []
    failures = []
    for path in paths:
        row = dict(path=path.relative_to(ROOT).as_posix(), **identity(path))
        expected = bindings[path]
        hashes = sorted(set(h for _, h in expected))
        row.update(recorded_sha256=hashes, existing_binding_matches=row['sha256'] in hashes if hashes else None)
        if hashes and row['sha256'] not in hashes:
            failures.append(dict(path=row['path'], issue='No recorded hash matches saved bytes', bindings=expected))
        if path.suffix == '.npz':
            try:
                with zipfile.ZipFile(path) as archive:
                    members = {}
                    for member in archive.infolist():
                        if member.filename.endswith('.npy'):
                            with archive.open(member) as stream:
                                members[member.filename] = header(stream)
                    row['arrays'] = members
            except Exception as error:
                row['header_error'] = str(error)
                failures.append(dict(path=row['path'], issue='Array header error', error=str(error)))
        elif path.suffix == '.npy':
            try:
                with path.open('rb') as stream:
                    row['array'] = header(stream)
            except Exception as error:
                row['header_error'] = str(error)
                failures.append(dict(path=row['path'], issue='Array header error', error=str(error)))
        rows.append(row)
    # Recheck the untouched original partition and reference terrain used by
    # the current approved estuary proposal, separately from generated assets.
    source_rows = []
    current = read(PACKAGE/'profiles/carrand_estuary_review_v3.json')
    for name in ('partition', 'reference'):
        ref = current['inputs'][name]
        actual = identity(ROOT/ref['path'])
        ok = actual['sha256'] == ref['sha256']
        source_rows.append(dict(name=name, path=ref['path'], **actual, expected_sha256=ref['sha256'], passed=ok))
        if not ok:
            failures.append(dict(path=ref['path'], issue='Original source hash changed'))
    prior = None
    if args.previous:
        before = read(args.previous)
        now = {r['path']:r for r in rows}
        for old in before['assets']:
            new = now.get(old['path'])
            if new is None or (new['sha256'], new['bytes']) != (old['sha256'], old['bytes']):
                failures.append(dict(path=old['path'], issue='Previously retained asset missing or changed'))
        prior = dict(path=args.previous.resolve().relative_to(ROOT).as_posix(), **identity(args.previous))
    counts = Counter(Path(r['path']).suffix for r in rows)
    result = dict(schema='carrand-data-preservation-audit-v1', written_utc=datetime.now(timezone.utc).isoformat(),
        passed=not failures, scope='All saved NPY/NPZ/BIN and PNG/JPEG files under world_model/evidence, including superseded runs and fixtures; two directly bound original inputs.',
        limitations=['Inventory and integrity verification, not an independent backup.', 'Existing unbound files receive their first inventory hash; a first hash alone cannot prove earlier integrity.', 'Array headers inspected without executing or materializing arrays; full numerical semantics and ZIP payload CRC are not tested here.', 'Older world archives and external asset libraries are outside this fresh scan.', 'Rolling driver checkpoints retain the latest state within a run; saved interruption/reference/resume work directories remain separate. Earlier overwritten intra-run states cannot be recovered by this inventory.'],
        previous_catalogue=prior, producer=dict(path=Path(__file__).resolve().relative_to(ROOT).as_posix(), **identity(Path(__file__))),
        summary=dict(asset_count=len(rows), array_containers=counts['.npy']+counts['.npz'], checkpoint_blobs=counts['.bin'], extension_counts=dict(counts), bytes=sum(r['bytes'] for r in rows), with_existing_binding=sum(bool(r['recorded_sha256']) for r in rows), matching_existing_binding=sum(r['existing_binding_matches'] is True for r in rows), json_documents_scanned=documents, original_inputs_checked=len(source_rows)),
        assets=rows, original_inputs=source_rows, failures=failures, seconds=time.monotonic()-started)
    with args.report.open('x', encoding='utf-8', newline='\n') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print(json.dumps(dict(passed=result['passed'], summary=result['summary'], failures=failures, seconds=result['seconds'])))
    return 0 if result['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
