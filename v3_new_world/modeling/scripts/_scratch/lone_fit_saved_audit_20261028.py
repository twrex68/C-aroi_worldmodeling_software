"""Read-only saved-result operand audit for R151; no terrain write.

REUSE CHECK: v61 report, saved start/raw/final arrays and the installed lone_fit
already contain the needed data and equation. This scratch script only compares them.
"""
from pathlib import Path
import json
import numpy as np
from scipy import ndimage

root = Path(__file__).resolve().parents[2]
rf = root / "intermediates/rf1"
out = rf / "mountain_lem_20261027_candidatefirst_full_v61_lp"
field = rf / "uplift_field_20261025_full_native_c34_lp/lp_uplift_field.npz"
partition = rf / "partition_20260924_v17d_lp/lp_partition.npz"
report = json.loads((out / "report.json").read_text(encoding="utf-8"))
rows = {int(r["lone"]): r for r in report["lone_summit_list"]}
all_rows = {int(r["lone"]): r for r in report["lone_prominence_v19"]["all_rows"]}
start = np.load(out / "lp_lem_start.npy", mmap_mode="r")
raw = np.load(out / "lp_lem_raw.npy", mmap_mode="r")
final = np.load(out / "lp_lem.npy", mmap_mode="r")
with np.load(partition) as p:
    cls = p["cls"]
with np.load(field) as a:
    upl = a["upl_type"]
    protect = a["protect"]
    target_field = a["lone_target"]
    ceiling = a["ceiling"]
    source_reference = a["source_reference_m"]
lab, n = ndimage.label(cls == 5, np.ones((3, 3), bool))
objects = ndimage.find_objects(lab)
domain = np.load(out / "lp_lem_domain.npy", mmap_mode="r")
near_upland = ndimage.binary_dilation(domain & (upl > 0), np.ones((3, 3), bool), 3)
audit = []
for i, row in sorted(rows.items()):
    sl = objects[i - 1]
    mask = (lab[sl] == i) & ~protect[sl]
    size = int(mask.sum())
    if size < 20:
        continue
    target = float(all_rows[i]["rule"]["target_old"])
    plateau = bool(near_upland[sl][lab[sl] == i].any())
    raw_sub = np.asarray(raw[sl])
    tgt_sub = target_field[sl]
    raw_yx = np.unravel_index(np.argmax(np.where(mask, raw_sub, -np.inf)), mask.shape)
    source_yx = np.unravel_index(np.argmax(np.where(mask, source_reference[sl], -np.inf)), mask.shape)
    tgt_yx = np.unravel_index(np.argmax(np.where(mask, tgt_sub, -np.inf)), mask.shape)
    final_sub = np.asarray(final[sl])
    final_yx = np.unravel_index(np.argmax(np.where(mask, final_sub, -np.inf)), mask.shape)
    dist = ndimage.distance_transform_edt(mask)
    ach = float(raw_sub[raw_yx])
    base = float(start[sl][mask].min())
    ratio = (target - base) / max(ach - base, 1e-12)
    def fit_to(t):
        rel = raw_sub.astype(np.float64) - base
        fitted = base + np.maximum(rel, 0) * np.clip((t-base)/max(ach-base,1), .002, 5) + np.minimum(rel, 0)
        return np.minimum(fitted, ceiling[sl])
    old_probe = fit_to(target)
    local_probe = fit_to(float(tgt_sub[raw_yx]))
    local_peak = np.unravel_index(np.argmax(np.where(mask, local_probe, -np.inf)), mask.shape)
    audit.append(dict(lone=i, reason=row["reason_v43"], px=size, source_crest_yx=[int(sl[0].start+source_yx[0]),int(sl[1].start+source_yx[1])], source_crest_target=float(tgt_sub[source_yx]),
                      old_probe_max=round(float(old_probe[mask].max()),1),
                      old_probe_final_mae=round(float(np.mean(np.abs(old_probe[mask]-final_sub[mask]))),3),
                      local_probe_max=round(float(local_probe[mask].max()),1),
                      local_probe_peak_target=round(float(tgt_sub[local_peak]),1),
                      local_probe_peak_target_error=round(float(local_probe[local_peak]-tgt_sub[local_peak]),1),
                      plateau=plateau, component_target=target,
                      local_target=row["target_used_m"],
                      prepared_start_min=round(base, 1), raw_max=round(ach, 1),
                      final_max=row["top"], ratio_to_component_target=round(ratio, 2),
                      raw_crest_local_target=round(float(tgt_sub[raw_yx]), 1),
                      raw_crest_yx=[int(sl[0].start + raw_yx[0]), int(sl[1].start + raw_yx[1])],
                      final_crest_yx=[int(sl[0].start + final_yx[0]), int(sl[1].start + final_yx[1])],
                      raw_crest_local_ceiling=round(float(ceiling[sl][raw_yx]), 1),
                      raw_crest_final_height=round(float(final[sl][raw_yx]), 1),
                      raw_crest_final_minus_local_target=round(float(final[sl][raw_yx] - tgt_sub[raw_yx]), 1),
                      raw_crest_core_depth_px=round(float(dist[raw_yx]), 1),
                      raw_crest_source_reference=round(float(source_reference[sl][raw_yx]), 1),
                      final_crest_source_reference=round(float(source_reference[sl][final_yx]), 1),
                      final_crest_core_depth_px=round(float(dist[final_yx]), 1),
                      target_crest_core_depth_px=round(float(dist[tgt_yx]), 1),
                      target_crest_source_reference=round(float(source_reference[sl][tgt_yx]), 1),
                      target_crest_yx=[int(sl[0].start + tgt_yx[0]), int(sl[1].start + tgt_yx[1])],
                      target_crest_raw_height=round(float(raw_sub[tgt_yx]), 1),
                      target_crest_final_height=round(float(final[sl][tgt_yx]), 1),
                      raw_relief_m=round(ach - base, 1),
                      target_relief_m=round(target - base, 1)))
height = [r for r in audit if r["reason"] == "height_off_local_target_v56"]
nonplat = [r for r in height if not r["plateau"]]
print(json.dumps(dict(schema="r151-saved-lone-fit-audit-v1", assessed_lones=n,
                      failing_rows=audit,
                      summary=dict(height_findings=len(height), plateau=len(height) - len(nonplat),
                                   nonplateau=len(nonplat),
                                   nonplateau_ratio_gt_5=sum(r["ratio_to_component_target"] > 5 for r in nonplat),
                                   nonplateau_ratio_p50=round(float(np.median([r["ratio_to_component_target"] for r in nonplat])), 2) if nonplat else None,
                                   raw_crest_ceiling_below_component_target_500m=sum(r["component_target"] - r["raw_crest_local_ceiling"] > 500 for r in nonplat),
                                   target_crest_raw_below_raw_max_500m=sum(r["raw_max"] - r["target_crest_raw_height"] > 500 for r in nonplat),
                                   target_crest_near_edge_le_2px=sum(r["target_crest_core_depth_px"] <= 2 for r in nonplat),
                                   raw_crest_final_at_local_target_1m=sum(abs(r["raw_crest_final_minus_local_target"]) <= 1 for r in nonplat))),
                 indent=2))
