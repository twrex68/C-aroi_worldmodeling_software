"""builder_D47V25 verification: per named-site zs (base) rise AND ceiling (summit) rise (R135-1: the two
should be EQUAL at every risen cell where the hard cap did not bind -- this is what "do not squash ranges"
looks like numerically), the stamp-base moat check (depth_below_stamp_base_m / depth_below_upland_m) before
(v25 flag off, proven bit-identical to the v23/v24 baseline) vs after (v25 flag on), via lib_moat_v1's own
ring-metric detector (read-only import from the predecessor builder_D47's scratch workspace -- not a
project script, no install, no write there). Read-only against rf1 and the sibling builder workspaces;
writes only into this workspace.

Reuses the EXACT same four named R129 sites as builder_D47FIX's site_table_v24.json (rows 4/5/7/8 of
builder_D47/site_measurements.json), so the v24 and v25 rows are directly comparable.
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

D47 = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_D47")
D47FIX = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_D47FIX")
WS = Path(__file__).resolve().parent
sys.path.insert(0, str(D47))
import lib_moat_v1 as LM  # noqa: E402

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")

sites = json.loads((D47 / "site_measurements.json").read_text(encoding="utf-8"))
# only the four named R129 sites (rows 4/5/7/8); site_measurements.json carries more probe points
SITE_ROWS = {4, 5, 7, 8}
sites = [s for s in sites if s.get("row") in SITE_ROWS]

part = np.load(RF / "partition_20260924_v17d_alturasia" / "alturasia_partition.npz", allow_pickle=True)
cls = part["cls"]
dy, dx = LM.mean_step_km("alturasia")
print("dy,dx km", dy, dx, "cls shape", cls.shape)

lab_lm, keep_ids_lm = LM.stamp_components(cls, min_px=20)  # lib_moat_v1's own labelling (>=20px, matches site_measurements.json comp_id)
stamp45 = np.isin(cls, (4, 5))
lab_sbr, n_sbr = ndimage.label(stamp45, np.ones((3, 3), bool))  # the producer's OWN labelling (no speck drop)

f_off = np.load(WS / "outC_v25_flagoff" / "alturasia_uplift_field.npz", allow_pickle=True)
f_on = np.load(WS / "outC_v25_flagon" / "alturasia_uplift_field.npz", allow_pickle=True)
tab_off = json.loads((WS / "outC_v25_flagoff" / "alturasia_uplift_table.json").read_text(encoding="utf-8"))
tab_on = json.loads((WS / "outC_v25_flagon" / "alturasia_uplift_table.json").read_text(encoding="utf-8"))

print("\n=== NULL PROOF (restated): v25 flag-off vs the v23/v24 baseline, every array ===")
# the baseline/v24-flagoff npz are read-only predecessor artifacts; compare against them directly here too
f_base = np.load(D47FIX / "outC_v23_baseline" / "alturasia_uplift_field.npz", allow_pickle=True)
keys_base = set(f_base.files)
keys_off = set(f_off.files)
print("key sets equal:", keys_base == keys_off, "only in baseline:", keys_base - keys_off, "only in v25off:", keys_off - keys_base)
all_equal = True
for k in sorted(keys_base & keys_off):
    a, b = f_base[k], f_off[k]
    try:
        eq = bool(np.array_equal(a, b))
    except Exception as e:
        eq = f"ERROR {e}"
        all_equal = False
    if eq is not True:
        all_equal = False
    print(f"  {k:20s} equal={eq}")
print("ALL ARRAYS BIT-EXACT (v25 off == v23/v24 baseline):", all_equal)
import hashlib
h_base = hashlib.sha256((D47FIX / "outC_v23_baseline" / "alturasia_uplift_field.npz").read_bytes()).hexdigest()
h_off = hashlib.sha256((WS / "outC_v25_flagoff" / "alturasia_uplift_field.npz").read_bytes()).hexdigest()
print("sha256 baseline  :", h_base)
print("sha256 v25 flagoff:", h_off)
print("npz FILE bytes identical:", h_base == h_off)

sbr_rep = tab_on.get("stamp_base_rise_v25") or {}
comps = {int(c["comp_id"]): c for c in sbr_rep.get("components", [])}
print("\nsbr_rep summary (v25 flag on):", {k: v for k, v in sbr_rep.items() if k not in ("components", "habitability_by_lat_band", "cap_reading")})

zs_off, ceil_off = f_off["z_start"], f_off["ceiling"]
zs_on, ceil_on = f_on["z_start"], f_on["ceiling"]
lone_tgt_off, lone_tgt_on = f_off["lone_target"], f_on["lone_target"]

print("\n=== PER-SITE TABLE (v25 flag off vs flag on): base (zs) rise AND summit (ceiling) rise ===")
out_rows = []
for s in sites:
    y, x = int(s["y"]), int(s["x"])
    my_cid = int(lab_sbr[y, x])
    comp_row = comps.get(my_cid)
    zs_rise = float(zs_on[y, x] - zs_off[y, x])
    ceil_rise = float(ceil_on[y, x] - ceil_off[y, x])
    row = dict(row=s["row"], name=s["name"], yx=[y, x], lib_moat_comp_id=s["comp_id"], producer_comp_id=my_cid,
               zs_v25_off=float(zs_off[y, x]), zs_v25_on=float(zs_on[y, x]), zs_rise_m=round(zs_rise, 3),
               ceiling_v25_off=float(ceil_off[y, x]), ceiling_v25_on=float(ceil_on[y, x]), ceiling_rise_m=round(ceil_rise, 3),
               base_summit_rise_equal=bool(abs(zs_rise - ceil_rise) < 1e-3),
               lone_target_v25_off=float(lone_tgt_off[y, x]), lone_target_v25_on=float(lone_tgt_on[y, x]),
               producer_component_report=comp_row)
    out_rows.append(row)
    print(json.dumps(row, indent=1))

print("\n=== STAMP-BASE (zs) MOAT CHECK: v25 off vs on, via lib_moat_v1 ring metrics ===")
moat_rows = []
for s in sites:
    cid = s["comp_id"]
    if cid not in set(keep_ids_lm.tolist()):
        print(f"row {s['row']}: comp_id {cid} not in lib_moat_v1 stamp_components keep set (speck?) -- skipping")
        continue
    r_off = LM.ring_metrics_for_component(zs_off, cls, lab_lm, cid, dy, dx)
    r_on = LM.ring_metrics_for_component(zs_on, cls, lab_lm, cid, dy, dx)
    moat_rows.append(dict(row=s["row"], name=s["name"], comp_id=cid,
                           off_any_octant_true_moat=r_off.get("any_octant_true_moat"),
                           off_moat_azimuthal_mean=r_off.get("moat_azimuthal_mean"),
                           off_depth_below_upland_m=r_off.get("depth_below_upland_m"),
                           off_depth_below_stamp_base_m=r_off.get("depth_below_stamp_base_m"),
                           on_any_octant_true_moat=r_on.get("any_octant_true_moat"),
                           on_moat_azimuthal_mean=r_on.get("moat_azimuthal_mean"),
                           on_depth_below_upland_m=r_on.get("depth_below_upland_m"),
                           on_depth_below_stamp_base_m=r_on.get("depth_below_stamp_base_m")))
    print(json.dumps(moat_rows[-1], indent=1))

(WS / "site_table_v25.json").write_text(json.dumps(out_rows, indent=1), encoding="utf-8")
(WS / "zs_moat_check_v25.json").write_text(json.dumps(moat_rows, indent=1), encoding="utf-8")
print("\nwrote site_table_v25.json, zs_moat_check_v25.json")
