"""Independent one-off readback of the bounded v9 restart evidence."""

import hashlib
import json
import os
from pathlib import Path
import time

import numpy as np


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    root = Path.cwd().resolve().parents[2]
    base = root / "ChatGPT/world_model/evidence/native_source_import_restart_384tile_v9_20261019"
    report = json.loads((base / "PROBE_RESULT.json").read_text(encoding="utf-8"))
    archive = base / "_recovery_generation_verified_native_0001"
    manifest = json.loads((archive / "RETAINED_ATTEMPT.json").read_text(encoding="utf-8"))
    saved = archive / "work/field.bin"
    active = base / "work/field.bin"
    npz = base / "generation/field.npz"
    if (report["source_tiles"] != 384 or report["injected_after_tiles"] != 360
            or report["result"]["tiles"] != 384 or report["result"]["cells"] != 1536 * 8192
            or manifest["retained_work"] is not True or manifest["retained_output"] is not False
            or saved.stat().st_size != 2365587456 or active.stat().st_size != 2365587456
            or npz.stat().st_size != report["result"]["npz_bytes"]
            or digest(npz) != report["result"]["npz_sha256"]):
        raise ValueError("Restart identity or retained artifact mismatch")
    expected = report["result"]["fields"]
    with np.load(npz, allow_pickle=False) as data:
        if len(expected) != 50 or set(data.files) != set(expected):
            raise ValueError("Restart field inventory mismatch")
        for name in data.files:
            array = data[name]
            if (array.shape != (1536, 8192)
                    or hashlib.sha256(memoryview(np.ascontiguousarray(array)).cast("B")).hexdigest()
                    != expected[name]):
                raise ValueError("Restart field mismatch: " + name)
    independent = dict(schema="bounded-native-restart-independent-v1", passed=True,
                       checked_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                       npz_sha256=digest(npz), members_verified=len(expected),
                       retained_slab_sha256=digest(saved),
                       active_slab_sha256=digest(active),
                       retained_bytes=saved.stat().st_size,
                       active_bytes=active.stat().st_size,
                       source_tiles=384, terrain_growth=False)
    final = base / "INDEPENDENT_CHECK.json"
    temporary = base / "INDEPENDENT_CHECK.json.tmp"
    with temporary.open("x", encoding="utf-8") as stream:
        json.dump(independent, stream, indent=2)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, final)
    print(json.dumps(independent), flush=True)


if __name__ == "__main__":
    main()
