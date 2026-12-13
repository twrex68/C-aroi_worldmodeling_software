"""Publish immutable LP build files and commit a verified batch manifest last."""
import hashlib
from contextlib import contextmanager
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import tempfile
import time

if os.name == 'nt':
    from .windows_job import ExclusiveRunLock as _writer_lock
else:
    from .refinement_feedback import _writer_lock
from .safe_io import file_identity


def checked_path(root, name):
    parts = PurePosixPath(name).parts
    if (not parts or PurePosixPath(name).as_posix() != name or
            any(part in {'.', '..', '/'} or ':' in part or '\\' in part for part in parts)):
        raise ValueError(f'Invalid production path {name!r}')
    path = root.joinpath(*parts)
    if not path.resolve().is_relative_to(root.resolve()):
        raise ValueError(f'Outside production directory: {path}')
    return path


def occupied(root):
    size = 0
    for child in root.rglob('*'):
        if child.is_symlink() or getattr(child.lstat(), 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError(f'Unexpected link in production store: {child}')
        if child.is_file():
            size += child.stat().st_size
    return size


@contextmanager
def store_lock(path, timeout=60):
    """Serialize short commits from independent coastal, water and land workers."""
    from contextlib import ExitStack
    deadline = time.monotonic() + timeout
    with ExitStack() as stack:
        while True:
            try:
                stack.enter_context(_writer_lock(path))
                break
            except OSError as exc:
                busy = isinstance(exc, BlockingIOError) or getattr(exc, "winerror", None) in {32, 33}
                if not busy or time.monotonic() >= deadline:
                    raise
                time.sleep(0.1)
        yield


def install(path, source, identity, root, used, cap, reserve):
    if path.exists():
        if file_identity(path) != identity:
            raise ValueError(f'Existing immutable file has different content: {path}')
        return used
    size = identity['bytes']
    if used + size > cap or shutil.disk_usage(root).free - size < reserve:
        raise OSError('LP production quota or volume free-space reserve reached')
    path.parent.mkdir(parents=True, exist_ok=True)
    # Deterministic staging name permits clean restart after an interrupted copy.
    staging = path.with_name('.' + path.name + '.lp-part')
    if staging.exists():
        raise ValueError(f'Unreconciled partial at {staging}')
    try:
        with staging.open('xb') as writer, source.open('rb') as reader:
            shutil.copyfileobj(reader, writer, length=1024*1024)
            writer.flush()
            os.fsync(writer.fileno())
        if file_identity(staging) != identity:
            raise ValueError(f'Copy differs from approved input: {source}')
        os.replace(staging, path)
    finally:
        staging.unlink(missing_ok=True)
    return used + size


def audit_growth(root, scratch, used, policy):
    interval = policy.get('audit_interval_bytes')
    if not interval or used < interval:
        return used
    directory = root/'audits'
    audits = sorted(directory.glob('retention-*.json')) if directory.exists() else []
    payload_bytes = used - sum(a.stat().st_size for a in audits)
    band = payload_bytes // interval
    if band <= 0:
        return used
    marker = directory/f'retention-{band:06}.json'
    if marker.exists():
        return used
    checked = {}
    for receipt in sorted((root/'releases').glob('*.json')):
        manifest = json.loads(receipt.read_bytes())
        for name, identity in manifest['files'].items():
            if name not in checked:
                if file_identity(checked_path(root, name)) != identity:
                    raise ValueError(f'External audit detected changed content: {name}')
                checked[name] = identity
            elif checked[name] != identity:
                raise ValueError(f'Conflicting release identities: {name}')
    record = dict(interval_bytes=interval, interval_number=band,
                  retained_bytes_before_audit=used, verified_products=len(checked),
                  inventory_sha256=hashlib.sha256(json.dumps(checked,sort_keys=True).encode()).hexdigest())
    doc = scratch/'audit.json'
    doc.write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
    return install(marker,doc,file_identity(doc),root,used,policy['cap_bytes'],policy['min_free_bytes'])


def publish(root, batch, files, summary, policy, work):
    """Files map portable names to (source path, expected SHA256/length)."""
    from .terrain_quality import check_publication_sources
    check_publication_sources(files, summary)
    root = Path(root)
    if root.is_symlink() or root.resolve() != root.absolute():
        raise ValueError('Production root resolves elsewhere')
    if not batch or not all(c.isascii() and (c.isalnum() or c in '-_') for c in batch):
        raise ValueError('Invalid batch name')
    allowed = {'terrain', 'water', 'drainage', 'restart'}
    targets = set()
    for name in files:
        target = checked_path(root, name)
        if PurePosixPath(name).parts[0] not in allowed or name.endswith('.lp-part'):
            raise ValueError(f'Unexpected product: {name}')
        if target in targets:
            raise ValueError(f'Duplicate production path: {name}')
        targets.add(target)
    for src, identity in files.values():
        if file_identity(src) != identity:
            raise ValueError(f'Source integrity mismatch: {src}')
    manifest = dict(schema='lp-production-batch-v1', batch=batch, whole_lp_complete=False,
                    summary=summary, files={name: identity for name, (_, identity) in sorted(files.items())})
    data = (json.dumps(manifest, indent=2, sort_keys=True)+'\n').encode()
    root.mkdir(parents=True, exist_ok=True)
    work.mkdir(parents=True, exist_ok=True)
    manifest_name = 'releases/' + batch + '.json'
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        doc = Path(tmp)/'manifest.json'
        doc.write_bytes(data)
        sequence = [*sorted(files.items()), (manifest_name, (doc, file_identity(doc)))]
        with store_lock(root/'.lp-writer.lock'):
            used = occupied(root)
            for name, (source, identity) in sequence:
                target = checked_path(root, name)
                staging = target.with_name('.'+target.name+'.lp-part')
                if staging.exists():
                    # Only the exact reserved staging path for this immutable entry is disposable.
                    used -= staging.stat().st_size
                    staging.unlink()
                used = install(target, source, identity, root, used, policy['cap_bytes'], policy['min_free_bytes'])
            used = audit_growth(root, Path(tmp), used, policy)
            if occupied(root) != used:
                raise ValueError('External store changed during publication')
    return dict(manifest=manifest_name, sha256=hashlib.sha256(data).hexdigest(),
                verified_files=len(files), retained_bytes=used, cap_bytes=policy['cap_bytes'])
