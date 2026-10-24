"""REUSE CHECK: v9 assembler/retry reused; this one-off probe is not a producer."""

import hashlib
import json
import os
from pathlib import Path
import time

import numpy as np
import l3_source_support_v9 as source


ROOT = Path.cwd().resolve().parents[2]
PROFILE = ROOT / "ChatGPT/world_model/profiles/lp_verified_native_source_contract_v1.json"
BASE = ROOT / "ChatGPT/world_model/evidence/native_source_import_restart_384tile_v9_20261019"
EXPECTED_PROFILE = "6b7ee32a48d71ab8c048b7b383a92d5b806188e0e183c2a787d2eb17870502c2"
EXPECTED_SOURCE = "e8c59136ea965703993195273a5f8583dacd82016811139c12e549c61e900207"


def checked(ref):
    path = (ROOT / ref["path"]).resolve()
    if not path.is_relative_to(ROOT) or not path.is_file():
        raise ValueError("Source path outside project or missing")
    if source._identity(path) != ref["sha256"]:
        raise ValueError("Source input identity mismatch")
    return path


class BoundedReader:
    def __init__(self, base, inject):
        self.base = base
        self.groups = base.groups[:48]
        self.inject = inject
        self.reads = 0

    def _checked(self, ref):
        return self.base._checked(ref)

    def read(self, group_number, tile_id, required_fields):
        if self.inject and self.reads == 360:
            print("EXPECTED INTERRUPTION after 360 verified tile reads", flush=True)
            raise RuntimeError("intentional bounded import interruption")
        value = self.base.read(group_number, tile_id, required_fields)
        self.reads += 1
        return value


def main():
    if Path.cwd().name != "scripts" or source._identity(PROFILE) != EXPECTED_PROFILE:
        raise ValueError("Pinned project interpreter location or profile differs")
    if source._identity(Path(source.__file__)) != EXPECTED_SOURCE:
        raise ValueError("Pinned source assembler differs")
    cfg = json.loads(PROFILE.read_text(encoding="utf-8"))
    partition_path = checked(cfg["legacy_inputs"]["partition"])
    reference_path = checked(cfg["legacy_inputs"]["reference"])
    rollout_path = checked(cfg["rollout"])
    reader_base = source.VerifiedNativeSource(ROOT, rollout_path, cfg["rollout"]["sha256"])
    if len(reader_base.groups) != 240 or cfg["rollout"]["tiles"] != 1920:
        raise ValueError("Unexpected verified source inventory")
    contract = dict(cfg)
    contract["rollout"] = dict(cfg["rollout"], tiles=384)
    contract["native_shape_yx"] = [1536, 8192]
    contract["native_cells"] = 1536 * 8192
    BASE.mkdir(exist_ok=True)
    if (BASE / "PROBE_RESULT.json").exists():
        raise ValueError("Completed probe already exists")
    work, out = BASE / "work", BASE / "generation"
    retained = source.prepare_verified_native_retry(
        ROOT, work, out, "field.npz", "table.json", EXPECTED_PROFILE,
        "native_import_restart_probe_20261019.py")
    reader = BoundedReader(reader_base, inject=retained is None)
    start = time.perf_counter()
    with np.load(partition_path, allow_pickle=False) as part:
        partition = {k: part[k][:1536, :] for k in ("cls", "lake_id")}
        reference = np.load(reference_path, mmap_mode="r")[:1536, :]
        result = source.assemble_verified_native_field(
            reader, contract, partition, reference, work, out / "field.npz")
    if retained is None or reader.reads != 384:
        raise ValueError("Restart did not use the retained prior attempt")
    report = dict(schema="bounded-native-restart-probe-v1", terrain_growth=False,
                  source_tiles=384, native_shape_yx=[1536, 8192],
                  injected_after_tiles=360, retained=str(retained.relative_to(ROOT)),
                  result=result, elapsed_seconds=round(time.perf_counter() - start, 3),
                  source_sha256=EXPECTED_SOURCE, profile_sha256=EXPECTED_PROFILE)
    target = BASE / "PROBE_RESULT.json"
    temporary = BASE / "PROBE_RESULT.json.tmp"
    with temporary.open("x", encoding="utf-8") as stream:
        json.dump(report, stream, indent=2)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, target)
    print(json.dumps(dict(tiles=result["tiles"], slab_bytes=result["staging_raw_bytes"],
                          npz_bytes=result["npz_bytes"], elapsed_seconds=report["elapsed_seconds"],
                          npz_sha256=result["npz_sha256"])), flush=True)


if __name__ == "__main__":
    main()
