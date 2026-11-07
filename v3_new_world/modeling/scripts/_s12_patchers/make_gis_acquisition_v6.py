"""Repair v5 stored-archive interruption recovery; retain the acquisition line.
REUSE CHECK: v5 (31 October) writes ZIP_STORED members but finalizes only at
exit. Existing payload ZIP tests require a central directory. Extend v5 with
CRC-checked local-record recovery and per-member close/fsync; no new runner.
"""
from pathlib import Path
import ast
import hashlib

root = Path(__file__).resolve().parents[1]
parent = (root / 'c1_etopo_windows_v5.py').read_bytes()
assert hashlib.sha256(parent).hexdigest() == '6598308b9f1ba6d851e6dca9ee044b76fd97ba67d460692a5dd9212c49296078'
extension = r'''

def stored_records(stream, allowed, max_asset_bytes):
    """Read only v5's unencrypted, non-ZIP64, CRC-complete stored records.

    A truncated final record is retained in its source, never admitted. A CRC
    error is corruption and blocks recovery instead of silently refetching.
    """
    import struct, zlib
    seen = set()
    while True:
        offset = stream.tell(); header = stream.read(30)
        if len(header) < 30:
            return
        v = struct.unpack('<I5H3I2H', header)
        if v[0] in (0x02014b50, 0x06054b50):
            return
        if v[0] != 0x04034b50 or v[2] != 0 or v[3] != 0:
            raise ValueError('Unsupported recovery ZIP header')
        if v[7] != v[8] or not 0 < v[7] <= max_asset_bytes:
            raise ValueError('Invalid recovery member size')
        name_bytes = stream.read(v[9]); extra = stream.read(v[10])
        if len(name_bytes) != v[9] or len(extra) != v[10]: return
        name = name_bytes.decode('utf-8')
        if name not in allowed or name in seen:
            raise ValueError('Unknown or duplicate recovery identity')
        raw = stream.read(v[7])
        if len(raw) != v[7]: return
        if zlib.crc32(raw) != v[6]: raise ValueError('Recovery CRC mismatch')
        seen.add(name)
        yield name, raw, offset


def acquire_raw_gis():
    """Recover verified raw assets, preserve failures, never qualify a bank."""
    import os, zipfile
    from urllib.parse import urlparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--raw-gis-catalog', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--recover-raw-archive')
    ap.add_argument('--recover-sha256')
    ap.add_argument('--budget-seconds', type=float, default=300)
    a = ap.parse_args(); catalog = Path(a.raw_gis_catalog)
    cfg = json.loads(catalog.read_text(encoding='utf-8')); out = Path(a.out)
    if out.exists() or cfg['purpose'] != 'raw-gis-discovery':
        raise ValueError('Fresh raw discovery output required')
    items = cfg['assets']; limit = int(cfg['max_download_bytes']); per = int(cfg['max_asset_bytes'])
    if not 1 <= len(items) <= 40 or not 0 < per <= limit <= 700*2**20:
        raise ValueError('Bounded acquisition required')
    ids = [v['id'] for v in items]
    if len(ids) != len(set(ids)) or any(not s.replace('_','').isalnum() for s in ids):
        raise ValueError('Invalid identities')
    if any(urlparse(row['url']).scheme != 'https' for row in items):
        raise ValueError('HTTPS required')
    if not 40 <= a.budget_seconds <= 1800: raise ValueError('Invalid time budget')
    if bool(a.recover_raw_archive) != bool(a.recover_sha256):
        raise ValueError('Recovery requires exact source hash')
    source = Path(a.recover_raw_archive) if a.recover_raw_archive else None
    if source and hashlib.file_digest(source.open('rb'), 'sha256').hexdigest() != a.recover_sha256:
        raise ValueError('Recovery source identity changed')
    out.mkdir(); archive = out/'raw_gis_assets.zip'; total = 0; complete = set()
    deadline = time.monotonic() + a.budget_seconds
    report = dict(schema='raw-gis-discovery-v2', qualified_bank=False, assets=[], download_complete=False,
                  catalog_sha256=hashlib.sha256(catalog.read_bytes()).hexdigest(),
                  producer_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  recovery_source=str(source) if source else None, recovery_sha256=a.recover_sha256)
    rows = {v['id']+'.raw': v for v in items}

    def retain(name, raw, origin, **metadata):
        nonlocal total
        if not raw or len(raw) > per or total + len(raw) > limit:
            raise ValueError('Response exceeded declared bound')
        with zipfile.ZipFile(archive, 'a' if archive.exists() else 'x', compression=zipfile.ZIP_STORED) as bundle:
            bundle.writestr(name, raw)
        with archive.open('r+b') as stream: stream.flush(); os.fsync(stream.fileno())
        total += len(raw); complete.add(name)
        report['assets'].append(dict(rows[name], member=name, bytes=len(raw), origin=origin,
                                    sha256=hashlib.sha256(raw).hexdigest(), **metadata))
        print(origin, name, len(raw), flush=True)

    try:
        if source:
            with source.open('rb') as stream:
                for name, raw, offset in stored_records(stream, rows, per):
                    retain(name, raw, 'recovered_crc_verified', source_local_header_offset=offset)
        for name, row in rows.items():
            if name in complete: continue
            if time.monotonic() + 36 >= deadline: raise TimeoutError('Cooperative acquisition budget reached')
            started = time.monotonic(); chunks = []; count = 0
            with urllib.request.urlopen(row['url'], timeout=30) as response:
                metadata = dict(response_url=response.url, content_type=response.headers.get('Content-Type'))
                while True:
                    if time.monotonic() + 31 >= deadline: raise TimeoutError('Cooperative response budget reached')
                    chunk = response.read(min(256*1024, per-count+1))
                    if not chunk: break
                    chunks.append(chunk); count += len(chunk)
                    if count > per or total + count > limit: raise ValueError('Response exceeded declared bound')
            retain(name, b''.join(chunks), 'downloaded', seconds=time.monotonic()-started, **metadata)
        with zipfile.ZipFile(archive) as bundle:
            if set(bundle.namelist()) != set(rows) or bundle.testzip() is not None:
                raise ValueError('Final archive readback failed')
        report['download_complete'] = True
    except BaseException as exc:
        report['failure'] = dict(type=type(exc).__name__, message=str(exc))
        raise
    finally:
        report.update(download_bytes=total, missing_members=sorted(set(rows)-complete))
        if archive.exists():
            with archive.open('rb') as stream: report['archive_sha256'] = hashlib.file_digest(stream,'sha256').hexdigest()
        with (out/'manifest.json').open('x', encoding='utf-8') as stream:
            json.dump(report,stream,indent=2); stream.flush(); os.fsync(stream.fileno())
'''
s = parent.decode('utf-8')
start = s.index('\ndef acquire_raw_gis():')
end = s.index('\nif __name__ == "__main__":', start)
s = s[:start] + extension + s[end:]
ast.parse(s)
out = root/'c1_etopo_windows_v6.py'
assert not out.exists()
out.write_bytes(s.encode('utf-8'))
print(hashlib.sha256(out.read_bytes()).hexdigest())
