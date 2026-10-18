"""Build one review-only LP field from a retained source pack for a driver window.

This copies the historical LP field while applying the generic source carry to one
128x128 window. It is not Stage C recomputation or a production generation.
"""
import argparse
import hashlib
import json
import sys
import zipfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = ROOT / "v3_new_world/modeling/scripts"
sys.path.insert(0, str(SCRIPTS))
import l3_source_support_v1 as SOURCE


def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out).resolve()
    if out.exists():
        raise SystemExit(f"REFUSED: output exists: {out}")
    source_dir = ROOT / "v3_new_world/modeling/intermediates/rf1/uplift_field_20260927_v2_lp"
    source_path = source_dir / "lp_uplift_field.npz"
    pack_manifest = ROOT / "ChatGPT/world_model/evidence/carrand_source_carry_v3.work/carrand_feature_shore_support.json"
    meta = json.loads(pack_manifest.read_text(encoding="utf-8"))
    if sha(source_path) != meta["binding"]["source_field"]["sha256"]:
        raise SystemExit("REFUSED: source field differs from support binding")
    payload = pack_manifest.parent / meta["payload"]["path"]
    if sha(payload) != meta["payload"]["sha256"]:
        raise SystemExit("REFUSED: support payload hash mismatch")
    y, x = meta["origin_yx"]
    h, w = meta["shape"]
    win = np.s_[y:y+h, x:x+w]
    with np.load(payload, allow_pickle=False) as archived:
        support = {key: archived[key] for key in archived.files}
    support.update(binding=meta["binding"], land_floor_m=500.0, height_cap_m=8424.0)
    table = json.loads((source_dir / "lp_uplift_table.json").read_text(encoding="utf-8"))
    partition = ROOT / "v3_new_world/modeling/intermediates/rf1" / table["inputs"]["partition"]
    with np.load(partition / "lp_partition.npz", allow_pickle=False) as part:
        cls = part["cls"][win]
    reference_full = np.load(partition / "lp_elev_feathered.npy", mmap_mode="r")
    reference = np.asarray(reference_full[win]).copy()
    with np.load(source_path, allow_pickle=False) as src:
        fields = {key: src[key][win] for key in src.files}
        carried, report = SOURCE.rebase_stage_c(fields, reference, cls, support)
        out.mkdir(parents=True)
        with zipfile.ZipFile(out / "lp_uplift_field.npz", "w", compression=zipfile.ZIP_DEFLATED,
                             compresslevel=6, allowZip64=True) as archive:
            for key in src.files:
                original = src[key]
                updated = carried[key]
                if not np.array_equal(original[win], updated):
                    original[win] = updated
                with archive.open(f"{key}.npy", "w", force_zip64=True) as member:
                    np.save(member, original, allow_pickle=False)
                del original
            for key in ("source_reference_m", "source_plain_datum_m", "source_plain_active",
                        "source_feature_shift_m", "source_selected_water", "source_support_active",
                        "source_minimum_land_height_m"):
                if key == "source_reference_m":
                    array = np.asarray(reference_full).copy()
                elif key == "source_minimum_land_height_m":
                    array = np.full(reference_full.shape, -np.inf, dtype=carried[key].dtype)
                else:
                    array = np.zeros(reference_full.shape, dtype=carried[key].dtype)
                array[win] = carried[key]
                with archive.open(f"{key}.npy", "w", force_zip64=True) as member:
                    np.save(member, array, allow_pickle=False)
                del array
    table["review_only_source_window"] = {"origin_yx": [y, x], "shape": [h, w],
                                         "pack_sha256": sha(payload), "source_field_sha256": sha(source_path),
                                         "carry": report, "not_stage_c_recomputed": True}
    (out / "lp_uplift_table.json").write_text(json.dumps(table, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"out": str(out), "source_field_bytes": source_path.stat().st_size,
                      "output_field_bytes": (out / "lp_uplift_field.npz").stat().st_size,
                      "window": [y, x, h, w], "carry": report}, indent=2))


if __name__ == "__main__":
    main()
