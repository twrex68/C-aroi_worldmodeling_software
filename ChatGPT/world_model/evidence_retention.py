"""Losslessly resolve retired duplicate reports from a round's explicit aliases."""
import gzip
import hashlib
import json
from pathlib import Path

def retained_bytes(path):
    path=Path(path)
    if path.is_file():
        return path.read_bytes()
    for folder in path.parents:
        index=folder/'REPORT_ALIASES.json'
        if not index.is_file():
            continue
        key=path.relative_to(folder).as_posix()
        alias=json.loads(index.read_bytes())['aliases'].get(key)
        if alias is None:
            continue
        target=(folder/alias['retained']).resolve()
        if not target.is_relative_to(folder.resolve()) or target==path.resolve():
            raise ValueError('Report alias leaves its evidence round')
        data=target.read_bytes()
        if alias.get('encoding')=='gzip':
            data=gzip.decompress(data)
        if len(data)!=alias['bytes'] or hashlib.sha256(data).hexdigest()!=alias['sha256']:
            raise ValueError('Retained report differs from its immutable original')
        return data
    raise FileNotFoundError(path)

def retained_json(path):
    return json.loads(retained_bytes(path))

def verified_worker_bytes(worker,snapshot,expected_sha256):
    try:
        data=Path(worker).read_bytes()
    except FileNotFoundError:
        data=None
    if data is None or hashlib.sha256(data).hexdigest()!=expected_sha256:
        data=retained_bytes(snapshot)
    if hashlib.sha256(data).hexdigest()!=expected_sha256:
        raise ValueError('Worker and retained snapshot do not match the recorded source')
    return data
