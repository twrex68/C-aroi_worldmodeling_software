"""Tracked diagnostic of the existing verified-native v9 source import.

REUSE CHECK: October 19 native_import_restart_probe_20261019.py already
selects 48 verified groups; l3_source_support_v9 already assembles and
archives interrupted imports. This version only binds fresh tracked paths,
classifies a verified retained attempt, and writes a retry-compatible table.
It is not a production source importer or a full-sheet generation.
"""

import argparse
import json
import os
from pathlib import Path
import sys
import time

import numpy as np

# Same installed scripts tree; the tracker executes this file from _scratch.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import l3_source_support_v9 as source


ROOT = Path(__file__).resolve().parents[4]
SCRIPTS = ROOT / "v3_new_world/modeling/scripts"
RF = ROOT / "v3_new_world/modeling/intermediates/rf1"


def checked(ref):
    path = (ROOT / ref["path"]).resolve()
    if not path.is_relative_to(ROOT) or not path.is_file():
        raise ValueError("Source path outside project or missing")
    if source._identity(path) != ref["sha256"]:
        raise ValueError("Source input identity mismatch")
    return path


def output_path(raw):
    path = Path(raw)
    if not path.is_absolute() or path.is_symlink() or path.parent.is_symlink():
        raise ValueError("Absolute non-link output path required")
    resolved = path.resolve()
    if resolved.parent != RF.resolve(strict=True) or resolved == RF:
        raise ValueError("Output must be a fresh verified-source diagnostic under rf1")
    return resolved


def attempt_phase(out, profile_sha256, expected_slab_bytes):
    """Return fresh or rebuild; never infer success from directory existence."""
    out = output_path(str(out))
    work = out.with_name("_work_" + out.name + "_verified_native")
    archive = out.with_name("_recovery_" + out.name + "_verified_native_0001")
    others = list(out.parent.glob("_recovery_" + out.name + "_verified_native_[0-9][0-9][0-9][0-9]"))
    if out.exists() or work.exists() or work.is_symlink() or any(p != archive for p in others):
        raise ValueError("Fresh tracked output/work and sole recovery archive required")
    if not archive.exists():
        return "fresh", work, None
    if not archive.is_dir() or archive.is_symlink():
        raise ValueError("Recovery archive path is not a real directory")
    manifest = archive / "RETAINED_ATTEMPT.json"
    slab = archive / "work/field.bin"
    if (set(p.name for p in archive.iterdir()) != {"work", "RETAINED_ATTEMPT.json"}
            or (archive / "work").is_symlink()
            or not manifest.is_file() or manifest.is_symlink() or not slab.is_file()
            or slab.is_symlink() or slab.stat().st_size != expected_slab_bytes):
        raise ValueError("Retained native slab or manifest missing/mismatched")
    record = json.loads(manifest.read_text(encoding="utf-8"))
    if (record.get("schema") != "verified-native-retained-attempt-v1"
            or record.get("work") != str(work) or record.get("output") != str(out)
            or record.get("selected_profile_sha256") != profile_sha256
            or record.get("selected_producer") != Path(__file__).name
            or record.get("restart") != "rebuild from immutable verified source tiles"
            or record.get("retained_work") is not True
            or record.get("retained_output") is not False
            or record.get("verified_final_table") is not False
            or (archive / "output").exists()):
        raise ValueError("Retained native attempt identity differs")
    if set(p.name for p in (archive / "work").iterdir()) != {"field.bin"}:
        raise ValueError("Retained work has unexpected files")
    return "rebuild", work, archive


class BoundedReader:
    def __init__(self, base, group_count, interrupt_after, inject):
        self.base = base
        self.groups = base.groups[:group_count]
        self.interrupt_after = interrupt_after
        self.inject = inject
        self.reads = 0

    def _checked(self, ref):
        return self.base._checked(ref)

    def read(self, group_number, tile_id, required_fields):
        if self.inject and self.reads == self.interrupt_after:
            print(f"EXPECTED INTERRUPTION after {self.interrupt_after} verified tile reads", flush=True)
            raise RuntimeError("intentional bounded import interruption")
        value = self.base.read(group_number, tile_id, required_fields)
        self.reads += 1
        return value


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", required=True)
    ap.add_argument("--profile", required=True)
    ap.add_argument("--profile-sha256", required=True)
    ap.add_argument("--source-support-sha256", required=True)
    ap.add_argument("--source-groups", required=True, type=int)
    ap.add_argument("--source-tiles", required=True, type=int)
    ap.add_argument("--probe-groups", required=True, type=int)
    ap.add_argument("--probe-tiles", required=True, type=int)
    ap.add_argument("--shape-y", required=True, type=int)
    ap.add_argument("--shape-x", required=True, type=int)
    ap.add_argument("--interrupt-after", required=True, type=int)
    ap.add_argument("--expected-slab-bytes", required=True, type=int)
    if sys.argv[1:].count("--out") != 1:
        ap.error("exactly one --out is required")
    a = ap.parse_args()
    out = output_path(a.out)
    profile = Path(a.profile)
    if (not profile.is_absolute() or profile.is_symlink()
            or not profile.resolve().is_relative_to(ROOT)
            or len(a.profile_sha256) != 64 or len(a.source_support_sha256) != 64
            or min(a.source_groups, a.source_tiles, a.probe_groups, a.probe_tiles,
                   a.shape_y, a.shape_x, a.interrupt_after, a.expected_slab_bytes) <= 0
            or a.probe_groups > a.source_groups or a.probe_tiles > a.source_tiles
            or a.interrupt_after >= a.probe_tiles):
        raise ValueError("Invalid bounded verified-source inputs")
    phase, work, archive = attempt_phase(out, a.profile_sha256, a.expected_slab_bytes)
    if Path.cwd().resolve() != SCRIPTS or source._identity(profile) != a.profile_sha256:
        raise ValueError("Pinned project interpreter location or profile differs")
    if source._identity(Path(source.__file__)) != a.source_support_sha256:
        raise ValueError("Pinned source assembler differs")
    cfg = json.loads(profile.read_text(encoding="utf-8"))
    if (cfg["assembler"]["sha256"] != a.source_support_sha256
            or (ROOT / cfg["assembler"]["path"]).resolve() != Path(source.__file__).resolve()):
        raise ValueError("Profile and installed source assembler disagree")
    partition_path = checked(cfg["legacy_inputs"]["partition"])
    reference_path = checked(cfg["legacy_inputs"]["reference"])
    rollout_path = checked(cfg["rollout"])
    reader_base = source.VerifiedNativeSource(ROOT, rollout_path, cfg["rollout"]["sha256"])
    if len(reader_base.groups) != a.source_groups or cfg["rollout"]["tiles"] != a.source_tiles:
        raise ValueError("Unexpected verified source inventory")
    contract = dict(cfg)
    contract["rollout"] = dict(cfg["rollout"], tiles=a.probe_tiles)
    contract["native_shape_yx"] = [a.shape_y, a.shape_x]
    contract["native_cells"] = a.shape_y * a.shape_x
    reader = BoundedReader(reader_base, a.probe_groups, a.interrupt_after,
                           inject=phase == "fresh")
    start = time.perf_counter()
    with np.load(partition_path, allow_pickle=False) as part:
        partition = {k: part[k][:a.shape_y, :a.shape_x] for k in ("cls", "lake_id")}
        reference = np.load(reference_path, mmap_mode="r")[:a.shape_y, :a.shape_x]
        result = source.assemble_verified_native_field(
            reader, contract, partition, reference, work, out / "field.npz")
    if phase != "rebuild" or reader.reads != a.probe_tiles or result["tiles"] != a.probe_tiles:
        raise ValueError("Bounded restart did not read all verified tiles")
    table = dict(producer=Path(__file__).name, generation=out.name,
                 source_pre_fit=True, terrain_complete=False,
                 inputs=dict(verified_native_profile_sha256=a.profile_sha256,
                             verified_native_rollout_sha256=cfg["rollout"]["sha256"]),
                 verified_native_import=result,
                 diagnostic=dict(schema="bounded-native-restart-probe-v2",
                                 source_groups=a.source_groups, source_tiles=a.source_tiles,
                                 probe_groups=a.probe_groups, probe_tiles=a.probe_tiles,
                                 injected_after_tiles=a.interrupt_after,
                                 native_shape_yx=[a.shape_y, a.shape_x],
                                 expected_slab_bytes=a.expected_slab_bytes,
                                 retained=str(archive.relative_to(ROOT)),
                                 elapsed_seconds=round(time.perf_counter() - start, 3),
                                 source_sha256=a.source_support_sha256,
                                 profile_sha256=a.profile_sha256))
    temporary = out / "table.json.tmp"
    with temporary.open("x", encoding="utf-8") as stream:
        json.dump(table, stream, indent=2)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, out / "table.json")
    print(json.dumps(dict(tiles=result["tiles"], slab_bytes=result["staging_raw_bytes"],
                          npz_bytes=result["npz_bytes"], npz_sha256=result["npz_sha256"])),
          flush=True)


if __name__ == "__main__":
    main()
