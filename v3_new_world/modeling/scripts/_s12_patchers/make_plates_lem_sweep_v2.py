"""Patcher (S12): plates_lem_sweep_v1 -> v2. Finding: the driver's family metric (all unprotected range+lone pixels)
is not the Stage A instrument (Earth 'relief core': land >= 5 km from the sea and >= 15 km from the window edge,
30-km relief >= the core median). The mountain mask includes the range-to-plain edge, inflating the 15-40 km band
and the hull deficit (LP himalayan D0.2 A0: 1.76/1.74 by the driver, 1.33/1.06 by the Earth instrument).
v2 re-scores every run from its SAVED heights with the identical instrument (c1_dem_anchors_v1.metrics on the same
relief-core definition), and applies the R87-2 criterion to those parity numbers. No run is repeated."""
from pathlib import Path
S = Path(__file__).resolve().parents[1]
p = (S / "plates_lem_sweep_v1.py").read_text(encoding="utf-8")
p = p.replace('"""\nplates_lem_sweep_v1.py --', '"""\nplates_lem_sweep_v2.py -- v1 scoring with the EARTH-IDENTICAL instrument (Stage A relief core, recomputed\n'
              'from each run\'s saved heights); the driver\'s mountain-pixel numbers are kept in the table for reference.\n\nplates_lem_sweep_v1.py --', 1)
p = p.replace("from PIL import Image, ImageDraw\n", "from PIL import Image, ImageDraw\nfrom scipy import ndimage\n", 1)
p = p.replace("C, GAP = 380, 8\n", '''C, GAP = 380, 8


def parity(z, cls, s):
    """Stage A's relief-core metrics on a Cëaroi window (same definition as c1_dem_anchors_v1.main)."""
    z = z.astype(np.float64)
    land = ~np.isin(cls, (0, 1, 2))
    edge = np.ones(z.shape, bool); edge[1:-1, 1:-1] = False
    core = land & (ndimage.distance_transform_edt(land) * s >= 5.0) & (ndimage.distance_transform_edt(~edge) * s >= 15.0)
    n30 = max(3, int(round(30 / s)) | 1)
    rel = ndimage.maximum_filter(z, n30) - ndimage.minimum_filter(z, n30)
    rc = core & (rel >= np.median(rel[core]))
    return DA.metrics(z, s, rc, land, edge | ~land)
''', 1)
old = """                r = json.loads((g / "report.json").read_text(encoding="utf-8"))
                fb = r["family_bands_vs_earth"].get(earth, {})
                ratios = {k: v.get("lem_over_earth") for k, v in fb.items()}"""
new = """                r = json.loads((g / "report.json").read_text(encoding="utf-8"))
                fb = r["family_bands_vs_earth"].get(earth, {})
                driver_ratios = {k: v.get("lem_over_earth") for k, v in fb.items()}
                zz_ = np.load(g / f"{slug}_lem.npy")
                y0_, x0_, h_, w_ = r["window"]
                part_ = json.loads((RF / f"uplift_field_20260924_v1_{slug}" / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))["inputs"]["partition"]
                cls_ = np.load(RF / part_ / f"{slug}_partition.npz")["cls"][y0_:y0_ + h_, x0_:x0_ + w_]
                sc_ = min(DA.SCALES_KM, key=lambda v: abs(v - r["step_km"]))
                anc = json.loads((RF / "dem_anchors_20260924_v1/anchors.json").read_text(encoding="utf-8"))["windows"][earth]["scales"][str(sc_)]["relief_core"]
                pm = parity(zz_, cls_, r["step_km"])
                ratios = {k: round(pm["band_rms_m"][k] / anc["band_rms_m"][k], 2) for k in ("2-6km", "6-15km", "15-40km")}
                ratios["hull_deficit_30km"] = round(pm["hull_deficit_30km_m"] / anc["hull_deficit_30km_m"], 2)"""
assert p.count(old) == 1; p = p.replace(old, new, 1)
p = p.replace("                                 ratios=ratios, band_ok=band_ok,", "                                 ratios=ratios, driver_ratios=driver_ratios, band_ok=band_ok,", 1)
p = p.replace('"PASS = every band within +-25% of Earth and the 30-km hull deficit within +-30%, all gates green. "', '"PASS (Earth-identical relief-core instrument) = every band within +-25% of Earth and the 30-km hull deficit within +-30%, all gates green. "', 1)
(S / "plates_lem_sweep_v2.py").write_text(p, encoding="utf-8"); print("v2 written")
