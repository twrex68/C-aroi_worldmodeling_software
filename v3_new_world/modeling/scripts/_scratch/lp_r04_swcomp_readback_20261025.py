"""One-off independent exact-source readback for the authorized R04 crop."""
# REUSE CHECK: the installed v13 source reader and prior R04/P5 readback records were
# reviewed; this short independent audit checks saved bytes without importing producer code.
import hashlib
import json
import os
import time
import zipfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
PROFILE = ROOT / "ChatGPT/world_model/profiles/lp_verified_native_source_contract_v1.json"
FIELD = ROOT / "v3_new_world/modeling/intermediates/rf1/uplift_field_20261025_lp_r04_swcomp_crop_v34/lp_uplift_field.npz"
TABLE = FIELD.with_name("lp_uplift_table.json")
REPORT = ROOT / "ChatGPT/world_model/evidence/LP_R04_20261025/swcomp_field_readback_v1.json"
sha = lambda p: hashlib.file_digest(p.open("rb"), "sha256").hexdigest()
checked = lambda ref: ROOT / ref["path"]
t0 = time.perf_counter()
p = json.loads(PROFILE.read_text(encoding="utf-8"))
rref = p["rollout"]
rollout_path = checked(rref)
assert sha(rollout_path) == rref["sha256"]
rollout = json.loads(rollout_path.read_text(encoding="utf-8"))
assert rollout["passed"] and rollout["full_native_source_tiles_complete"]
table = json.loads(TABLE.read_text(encoding="utf-8"))
crop = table["verified_native_composite_window"]["window_yxhw"]
assert crop == [3224, 3828, 611, 707]
assert table["review_only"] and table["source_pre_fit"] and not table["terrain_complete"]
assert len(table["verified_native_windows"]) == 21
assert FIELD.stat().st_size == table["verified_native_windows_summary"]["field_bytes"] < 268435456
field_sha = sha(FIELD)
assert field_sha == table["verified_native_windows_summary"]["field_sha256"]
with zipfile.ZipFile(FIELD) as z:
    assert z.testzip() is None
mapping = {key: key for key in p["core_fields"]}
mapping.update(dict(zip(
    ("source_reference_m", "source_cls", "source_lake_id", "source_legacy_reference_m",
     "source_legacy_cls", "source_legacy_lake_id", "source_plain_datum_m", "source_plain_active",
     "source_feature_shift_m", "source_selected_water", "source_support_active",
     "source_minimum_land_height_m", "source_water_body_code", "source_water_surface_m",
     "source_water_bed_m", "source_water_depth_m", "source_water_feature_id",
     "source_water_island", "protect", "outlets"), p["native_roles"].values())))
mapping.update(dict(zip(
    ("source_design_fixed", "source_fixed_bank", "source_design_target_m", "source_bank_active",
     "source_valley_active", "source_inner_bank", "source_land_target_m", "source_land_shift_m",
     "source_legacy_outlets"), p["land_priority_roles"].values())))
assert len(mapping) == 50 and len(set(mapping.values())) == 50
owner = np.zeros((crop[2], crop[3]), dtype=np.uint8)
tiles = []
groups = {}
for entry in table["verified_native_composite_window"]["source_tiles"]:
    g, tile_id = entry["group_number"], entry["tile_id"]
    if g not in groups:
        row = rollout["groups"][g - 1]
        assert row["group_number"] == g
        for kind in ("producer_control", "verifier_control"):
            ref = row[kind]
            assert checked(ref).stat().st_size == ref["bytes"] and sha(checked(ref)) == ref["sha256"]
        control = json.loads(checked(row["producer_control"]).read_text(encoding="utf-8"))
        verifier = json.loads(checked(row["verifier_control"]).read_text(encoding="utf-8"))
        assert control["passed"] and verifier["passed"]
        assert verifier["inputs"]["group_control"]["sha256"] == row["producer_control"]["sha256"]
        groups[g] = {t["tile_id"]: t for t in control["tiles"]}
    tile = groups[g][tile_id]
    assert tile["payload"]["bytes"] == checked(tile["payload"]).stat().st_size
    assert sha(checked(tile["payload"])) == tile["payload"]["sha256"]
    y0, y1, x0, x1 = tile["bbox"]
    assert entry["native_bbox"] == [y0, y1, x0, x1]
    a, b = max(y0, crop[0]), min(y1, crop[0] + crop[2])
    c, d = max(x0, crop[1]), min(x1, crop[1] + crop[3])
    assert a < b and c < d
    owner[a-crop[0]:b-crop[0], c-crop[1]:d-crop[1]] += 1
    with np.load(checked(tile["payload"]), allow_pickle=False) as src:
        assert list(src["native_bbox"]) == [y0, y1, x0, x1]
        tiles.append((src_path := checked(tile["payload"]), (a, b, c, d), (y0, x0)))
assert owner.min() == owner.max() == 1
comparisons = 0
with np.load(FIELD, allow_pickle=False) as out:
    assert set(out.files) == set(mapping)
    for target, source in mapping.items():
        arr = out[target]
        assert arr.shape == tuple(p["native_shape_yx"])
        for src_path, (a, b, c, d), (y0, x0) in tiles:
            with np.load(src_path, allow_pickle=False) as src:
                sample = src[source][a-y0:b-y0, c-x0:d-x0]
            actual = arr[a:b, c:d]
            assert actual.dtype == sample.dtype and actual.tobytes() == sample.tobytes(), (target, src_path)
            comparisons += 1
report = dict(passed=True, field_sha256=field_sha, field_bytes=FIELD.stat().st_size,
              crop_yxhw=crop, source_tiles=len(tiles), coverage_cells=int(owner.size),
              coverage_min=int(owner.min()), coverage_max=int(owner.max()), fields=len(mapping),
              comparisons=comparisons, source_groups=len(groups), review_only=True,
              source_pre_fit=True, terrain_complete=False, seconds=round(time.perf_counter()-t0, 3))
REPORT.parent.mkdir(parents=True, exist_ok=True)
with REPORT.open("w", encoding="utf-8", newline="\n") as f:
    json.dump(report, f, indent=2)
    f.write("\n")
    f.flush()
    os.fsync(f.fileno())
print(json.dumps(report))
