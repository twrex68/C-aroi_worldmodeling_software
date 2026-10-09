"""builder_D47FIX verification: per named-site zs/ceiling rise (v23 vs v24-on), the moat check on the START
surface (zs) before/after via lib_moat_v1's own detector, and the null-proof array comparison (v23 vs
v24-flag-off). Read-only; writes only into this workspace."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

D47 = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_D47")
WS = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_D47FIX")
sys.path.insert(0, str(D47))
import lib_moat_v1 as LM  # noqa: E402

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")

sites = json.loads((D47 / "site_measurements.json").read_text(encoding="utf-8"))

part = np.load(RF / "partition_20260924_v17d_alturasia" / "alturasia_partition.npz", allow_pickle=True)
cls = part["cls"]
dy, dx = LM.mean_step_km("alturasia")
print("dy,dx km", dy, dx, "cls shape", cls.shape)

lab_lm, keep_ids_lm = LM.stamp_components(cls, min_px=20)  # lib_moat_v1's own labelling (>=20px, matches site_measurements.json comp_id)

stamp45 = np.isin(cls, (4, 5))
lab_sbr, n_sbr = ndimage.label(stamp45, np.ones((3, 3), bool))  # the producer's OWN labelling (no speck drop) -- for matching its report rows

f_v23 = np.load(WS / "outC_v23_baseline" / "alturasia_uplift_field.npz", allow_pickle=True)
f_v24off = np.load(WS / "outC_v24_flagoff" / "alturasia_uplift_field.npz", allow_pickle=True)

print("\n=== NULL PROOF: v24 (flag off) vs v23 baseline, every array ===")
keys23 = set(f_v23.files)
keys24 = set(f_v24off.files)
print("key sets equal:", keys23 == keys24, "only in v23:", keys23 - keys24, "only in v24off:", keys24 - keys23)
all_equal = True
for k in sorted(keys23 & keys24):
    a, b = f_v23[k], f_v24off[k]
    try:
        eq = bool(np.array_equal(a, b))
    except Exception as e:
        eq = f"ERROR {e}"
        all_equal = False
    if eq is not True:
        all_equal = False
    print(f"  {k:20s} equal={eq}")
print("ALL ARRAYS BIT-EXACT:", all_equal)

tab23 = json.loads((WS / "outC_v23_baseline" / "alturasia_uplift_table.json").read_text(encoding="utf-8"))
tab24off = json.loads((WS / "outC_v24_flagoff" / "alturasia_uplift_table.json").read_text(encoding="utf-8"))
print("v24off stamp_base_rise_v24 report key:", tab24off.get("stamp_base_rise_v24"))

import hashlib
h23 = hashlib.sha256((WS / "outC_v23_baseline" / "alturasia_uplift_field.npz").read_bytes()).hexdigest()
h24off = hashlib.sha256((WS / "outC_v24_flagoff" / "alturasia_uplift_field.npz").read_bytes()).hexdigest()
print("sha256 v23 field  :", h23)
print("sha256 v24off field:", h24off)
print("npz FILE bytes identical:", h23 == h24off, "(note: npz headers can differ even with identical arrays; the array-level np.array_equal check above is authoritative)")

if (WS / "outC_v24_flagon").exists():
    f_v24on = np.load(WS / "outC_v24_flagon" / "alturasia_uplift_field.npz", allow_pickle=True)
    tab24on = json.loads((WS / "outC_v24_flagon" / "alturasia_uplift_table.json").read_text(encoding="utf-8"))
    sbr_rep = tab24on.get("stamp_base_rise_v24") or {}
    comps = {int(c["comp_id"]): c for c in sbr_rep.get("components", [])}
    print("\n=== PER-SITE TABLE (v23 vs v24 WITH --stamp-base-rise) ===")
    print("sbr_rep summary:", {k: v for k, v in sbr_rep.items() if k != "components"})
    zs23, ceil23 = f_v23["z_start"], f_v23["ceiling"]
    zs24, ceil24 = f_v24on["z_start"], f_v24on["ceiling"]
    out_rows = []
    for s in sites:
        y, x = int(s["y"]), int(s["x"])
        my_cid = int(lab_sbr[y, x])
        comp_row = comps.get(my_cid)
        row = dict(row=s["row"], name=s["name"], yx=[y, x], lib_moat_comp_id=s["comp_id"],
                   producer_comp_id=my_cid,
                   zs_v23=float(zs23[y, x]), zs_v24=float(zs24[y, x]), zs_rise=float(zs24[y, x] - zs23[y, x]),
                   ceiling_v23=float(ceil23[y, x]), ceiling_v24=float(ceil24[y, x]),
                   ceiling_rise=float(ceil24[y, x] - ceil23[y, x]),
                   producer_component_report=comp_row)
        out_rows.append(row)
        print(json.dumps(row, indent=1))

    print("\n=== START-SURFACE (zs) MOAT CHECK: v23 vs v24-on, via lib_moat_v1 ring metrics ===")
    moat_rows = []
    for s in sites:
        cid = s["comp_id"]
        if cid not in set(keep_ids_lm.tolist()):
            print(f"row {s['row']}: comp_id {cid} not in lib_moat_v1 stamp_components keep set (speck?) -- skipping")
            continue
        r23 = LM.ring_metrics_for_component(zs23, cls, lab_lm, cid, dy, dx)
        r24 = LM.ring_metrics_for_component(zs24, cls, lab_lm, cid, dy, dx)
        moat_rows.append(dict(row=s["row"], name=s["name"], comp_id=cid,
                               v23_zs_any_octant_true_moat=r23.get("any_octant_true_moat"),
                               v23_zs_moat_azimuthal_mean=r23.get("moat_azimuthal_mean"),
                               v23_zs_depth_below_upland_m=r23.get("depth_below_upland_m"),
                               v24_zs_any_octant_true_moat=r24.get("any_octant_true_moat"),
                               v24_zs_moat_azimuthal_mean=r24.get("moat_azimuthal_mean"),
                               v24_zs_depth_below_upland_m=r24.get("depth_below_upland_m")))
        print(json.dumps(moat_rows[-1], indent=1))
    (WS / "site_table_v24.json").write_text(json.dumps(out_rows, indent=1), encoding="utf-8")
    (WS / "zs_moat_check_v24.json").write_text(json.dumps(moat_rows, indent=1), encoding="utf-8")
    print("\nwrote site_table_v24.json, zs_moat_check_v24.json")
else:
    print("\n(outC_v24_flagon not present yet -- run it and re-run this script for the per-site table / moat check)")
