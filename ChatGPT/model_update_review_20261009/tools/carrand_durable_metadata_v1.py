"""Publish new Windows metadata after flushing its bytes; never replace evidence.

This improves the file-write boundary, not a host power-loss durability proof.
The pending file is retained if publication is interrupted.
"""
import json
import os
from prepare_carrand_region143_context_v3 import ROOT


def save(relative_path, value):
    path = ROOT / relative_path
    pending = path.with_name(path.name + '.pending')
    if path.exists():
        raise FileExistsError(path)
    raw = (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    with pending.open('xb') as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    # Windows rename refuses an existing destination. No historical file is replaced.
    os.rename(pending, path)
    if path.read_bytes() != raw:
        raise ValueError('Metadata readback differs: ' + str(path))
