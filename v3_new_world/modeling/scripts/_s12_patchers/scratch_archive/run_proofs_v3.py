#!/usr/bin/env python3
r"""run_proofs_v3.py -- S4 proofs for cearoi_diag_render_v3.py (this directory). ONLY READS rf1 (heights/partition
npy/npz); writes PNGs/JSON only into this workspace (builder_R3). Not part of the renderer deliverable itself.

Proof 1: the LP high-range "lattice" site (cause_ladder_v1.py's lp_himalaya: slug=lp, cy=4259, cx=3460 -- the SAME
  site plates_diagnostic_v1.py's lp_range_vs_himalaya case uses) at A1's original flat 0.40 km/px vs v3's
  native-clamped km/px. The "high-pass FFT axis-energy number" is worker_B's OWN comb_spectral().prominence (a
  high-pass-relief FFT radial-peak prominence; cearoi_comb_metrics_v1.py, unedited, imported not copied) plus its
  axis_lock companion, both already an established, ETOPO-calibrated metric in this project for exactly this kind
  of raster-grid imprint -- not an ad hoc metric invented for this proof.
Proof 2: a furniture check on an ET window (cause_ladder's et_canyon_edge site), rendered with v3.
Proof 3: bit-exact when requested km/px is already >= native (the clamp is then a no-op): v3's rendered array
  (land/bathy colour + unexaggerated hillshade, the actual pixels that would be saved) equals the SAME computation
  built directly from v1's own primitives at that same km/px.
"""
from __future__ import annotations
import sys, json, hashlib
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cearoi_diag_render_v3 as D3

WORKER_B = HERE.parent / "worker_B"
sys.path.insert(0, str(WORKER_B))
import cearoi_comb_metrics_v1 as CM          # Worker B's own established comb/axis metric suite, UNEDITED

RF = D3.RF
OUT = HERE / "out"; OUT.mkdir(exist_ok=True)
PLATES = HERE / "plates"; PLATES.mkdir(exist_ok=True)

results = {}

# =====================================================================================================================
# PROOF 1 -- the LP lattice site
# =====================================================================================================================
LP_SLUG, LP_CY, LP_CX = "lp", 4259, 3460
LP_HEIGHTS = RF / "drainage_integrity_20261001_b1_cc_lp" / "lp_elev_integrity.npy"
LP_PARTITION = RF / "partition_20261001_b1_cc_lp" / "lp_partition.npz"
A1_KM_PER_PX = 0.40              # A1's/plates_diagnostic_v1.py's one declared display sampling
LP_FOOTPRINT_KM = 260.0          # the same footprint plates_diagnostic_v1.py's lp_range_vs_himalaya case uses

proof_before = D3.unchanged_height_proof([LP_HEIGHTS, LP_PARTITION])

wins = {}

# "orig_0p40": what A1's ORIGINAL renderer actually produced -- v1's own primitives called directly at the flat
# 0.40 km/px, with NO F101 floor (v1 has none; this is the pre-fix behaviour, the defect itself).
geo_lp = D3.G3.sheet_geom(LP_SLUG)
z_native_lp = np.load(LP_HEIGHTS, mmap_mode="r")
lat0_lp, lon0_lp, _ = geo_lp.forward_cells([LP_CY], [LP_CX])
lat0_lp, lon0_lp = float(lat0_lp[0]), float(lon0_lp[0])
dy_lp, dx_lp = geo_lp.step_at(LP_CY, LP_CX)
native_step_lp = (abs(float(dy_lp)), abs(float(dx_lp)))
lat2d_a1, lon2d_a1, *_ = D3.local_latlon_grid(lat0_lp, lon0_lp, LP_FOOTPRINT_KM, LP_FOOTPRINT_KM, A1_KM_PER_PX,
                                               D3.CEAROI_KM_PER_DEG_LAT)
z2d_a1, cov_a1, *_ = D3.sample_sheet_elevation(geo_lp, z_native_lp, lat2d_a1, lon2d_a1, order=1)
wins["orig_0p40"] = dict(z=z2d_a1, coverage=cov_a1, km_per_px=A1_KM_PER_PX, native_step_km=native_step_lp,
                          requested_km_per_px=A1_KM_PER_PX, note=None)
print(f"[proof1] orig_0p40 (v1 path, UNCLAMPED): requested={A1_KM_PER_PX:.4f} used_km_per_px={A1_KM_PER_PX:.4f} "
      f"native_step_km={native_step_lp} shape={z2d_a1.shape}")

# "native_clamped": the SAME request (0.40 km/px) through v3's render_model_window -- F101 floors it to native.
win_v3 = D3.render_model_window(LP_SLUG, LP_CY, LP_CX, LP_HEIGHTS, LP_FOOTPRINT_KM, A1_KM_PER_PX,
                                 partition_path=LP_PARTITION)
wins["native_clamped"] = win_v3
print(f"[proof1] native_clamped (v3, same {A1_KM_PER_PX:.2f} request): used_km_per_px={win_v3['km_per_px']:.4f} "
      f"native_step_km={win_v3['native_step_km']} shape={win_v3['z'].shape} note={win_v3['note']}")

proof_after = D3.unchanged_height_proof([LP_HEIGHTS, LP_PARTITION])
assert proof_before == proof_after, "PROOF1 FAILED: render touched the input arrays"

# the established FFT/axis metric (worker_B's own module, unedited) -- footprint 110 km is the smallest footprint at
# which the NATIVE-resolution crop is >= 48 px on a side (CM.comb_spectral's own minimum for a resolved FFT number);
# also report at CM's own designed 64 km measurement window (axis_lock / orient_entropy only -- comb_spectral needs
# a bigger crop at native resolution to resolve, reported as None there, which CM itself already handles).
cm_report = {}
for fp_km in (64.0, 110.0):
    cm_report[fp_km] = {}
    for tag, s_km in (("orig_0p40", A1_KM_PER_PX), ("native_clamped", None)):
        met, _ = CM.model_window(LP_HEIGHTS, LP_SLUG, LP_CY, LP_CX, footprint_km=fp_km, s_km=s_km, rel_min=400.0)
        cs = met.get("comb_spectral") or {}
        cm_report[fp_km][tag] = dict(s_km=met["_s_km"], iso_shape=met["_iso_shape"], axis_lock=met["axis_lock"],
                                      orient_entropy=met["orient_entropy"], comb_prominence=cs.get("prominence"),
                                      comb_spacing_km=cs.get("spacing_km"),
                                      comb_angle_from_raster_deg=cs.get("angle_from_raster_deg"))
        print(f"[proof1][CM fp={fp_km}] {tag}: s_km={met['_s_km']} axis_lock={met['axis_lock']} "
              f"orient_entropy={met['orient_entropy']} comb_prom={cs.get('prominence')} "
              f"spacing_km={cs.get('spacing_km')}")

# 2-panel PNG: unexaggerated grayscale hillshade, same declared illumination, native-step panel upsampled for
# DISPLAY ONLY with nearest-neighbour (no new interpolation of the data -- just pixel replication so both panels
# are shown at a comparable screen size; the array each panel is COMPUTED from is at its own, different km/px).
fig, axes = plt.subplots(1, 2, figsize=(12, 6.8))
for ax, tag, title in zip(axes, ("orig_0p40", "native_clamped"),
                           ("A1 original: flat 0.40 km/px (upsamples past native -- the lattice)",
                            "v3, SAME 0.40 request: native-clamped km/px (F101 floor)")):
    w = wins[tag]
    sh = D3.hillshade(np.where(np.isnan(w["z"]), 0.0, w["z"]), w["km_per_px"], z_factor=1.0)
    ax.imshow(sh, cmap="gray", origin="upper", interpolation="nearest")
    ax.set_title(f"{title}\nused km/px={w['km_per_px']:.3f}  shape={sh.shape}", fontsize=9)
    ax.set_xticks([]); ax.set_yticks([])
fig.suptitle("LP high-range (himalaya) site, cy=4259 cx=3460 -- F101 native-step floor", fontsize=12, y=0.998)
fig.subplots_adjust(top=0.86, bottom=0.03, left=0.03, right=0.97, wspace=0.08)
lattice_png = PLATES / "proof1_lp_lattice_v3.png"
fig.savefig(lattice_png, dpi=140)
plt.close(fig)
print("[proof1] wrote", lattice_png)

results["proof1"] = dict(site=dict(slug=LP_SLUG, cy=LP_CY, cx=LP_CX), native_step_km=native_step_lp,
                          km_per_px=dict(orig=wins["orig_0p40"]["km_per_px"], native=wins["native_clamped"]["km_per_px"]),
                          cm_metrics=cm_report, plate=str(lattice_png), unchanged_height_proof=proof_before)

# =====================================================================================================================
# PROOF 2 -- furniture check, an ET window
# =====================================================================================================================
ET_SLUG, ET_CY, ET_CX = "ela_tarem", 1535, 2326
ET_HEIGHTS = RF / "drainage_integrity_20261001_c2_ela_tarem" / "ela_tarem_elev_integrity.npy"
ET_PARTITION = RF / "partition_20260925_v17e_ela_tarem" / "ela_tarem_partition.npz"
ET_FOOTPRINT_KM = 220.0

proof2_before = D3.unchanged_height_proof([ET_HEIGHTS, ET_PARTITION])
ew = D3.render_model_window(ET_SLUG, ET_CY, ET_CX, ET_HEIGHTS, ET_FOOTPRINT_KM, A1_KM_PER_PX,
                             partition_path=ET_PARTITION)

rgb = np.zeros(ew["z"].shape + (3,), np.float32)
land_mask = ew["coverage"] & ~ew["water"]
rgb[land_mask] = D3.colorize_land(ew["z"][land_mask])
rgb[ew["water"] & ew["coverage"]] = D3.MODEL_WATER_PLACEHOLDER_COLOR
sh = D3.hillshade(np.where(np.isnan(ew["z"]), 0.0, ew["z"]), ew["km_per_px"], z_factor=1.0)
rgb_shaded = D3.shade_rgb(rgb, sh)
rgb_shaded[~ew["coverage"]] = np.nan

world = D3.load_world()
fig = plt.figure(figsize=(9.0, 10.0))
ax = fig.add_axes([0.08, 0.10, 0.86, 0.60])      # top = 0.70, leaving clearance below the locator band
ax.imshow(rgb_shaded, origin="upper", interpolation="nearest")
ax.set_aspect("equal")
D3.graticule(ax, ew["lat2d"], ew["lon2d"], n=4)
D3.scalebar(ax, ew["km_per_px"])
D3.hatch_missing(ax, ew["coverage"], None)
ax.set_xticks([]); ax.set_yticks([])
ax.set_title(f"MODEL (Cëaroi) ET window -- v3 furniture check", fontsize=10, weight="bold")
locator_ax = D3.world_locator(fig, [0.38, 0.75, 0.24], world, ew["geo"],
                               *[int(round(v)) for v in ew["native_yx_box"]], slug=ET_SLUG)
cap = (f"ET furniture check (v3). FOOTPRINT {ET_FOOTPRINT_KM:.0f} km x {ET_FOOTPRINT_KM:.0f} km, requested "
       f"{A1_KM_PER_PX:.2f} km/px, rendered at {ew['km_per_px']:.3f} km/px (native step {ew['native_step_km']} km) "
       f"-- {ew['z'].shape[1]} x {ew['z'].shape[0]} px. Centre {ew['center'][0]:.4f}N, {ew['center'][1]:.4f}E, "
       f"native window y[{ew['native_yx_box'][0]:.0f}:{ew['native_yx_box'][1]:.0f}] "
       f"x[{ew['native_yx_box'][2]:.0f}:{ew['native_yx_box'][3]:.0f}] on {ET_SLUG}. "
       f"note={ew['note']!r}")
fig.text(0.05, 0.065, cap, fontsize=8.5, va="top", ha="left", wrap=True,
          bbox=dict(boxstyle="round", fc="#f6f6f2", ec="0.6"))
fig.suptitle("ET window -- v3 furniture check (locator / scale bar / graticule / caption)", fontsize=12, weight="bold")

furniture_png = PLATES / "proof2_et_furniture_v3.png"
fig.savefig(furniture_png, dpi=140, bbox_inches="tight", pad_inches=0.15)
plt.close(fig)
proof2_after = D3.unchanged_height_proof([ET_HEIGHTS, ET_PARTITION])
assert proof2_before == proof2_after, "PROOF2 FAILED: render touched the input arrays"

# locator overlap check: locator axes bbox (figure fraction) vs the main axes bbox (figure fraction) must not overlap
fig2_bbox_main = ax.get_position()
fig2_bbox_loc = locator_ax.get_position()
def overlaps(b1, b2):
    return not (b1.x1 <= b2.x0 or b2.x1 <= b1.x0 or b1.y1 <= b2.y0 or b2.y1 <= b1.y0)
locator_overlaps_panel = overlaps(fig2_bbox_main, fig2_bbox_loc)
print("[proof2] wrote", furniture_png, "locator_overlaps_panel=", locator_overlaps_panel,
      "locator_bbox=", (fig2_bbox_loc.x0, fig2_bbox_loc.y0, fig2_bbox_loc.x1, fig2_bbox_loc.y1),
      "panel_bbox=", (fig2_bbox_main.x0, fig2_bbox_main.y0, fig2_bbox_main.x1, fig2_bbox_main.y1))
results["proof2"] = dict(plate=str(furniture_png), locator_overlaps_panel=bool(locator_overlaps_panel),
                          km_per_px=ew["km_per_px"], native_step_km=ew["native_step_km"], note=ew["note"],
                          unchanged_height_proof=proof2_before)

# =====================================================================================================================
# PROOF 3 -- bit-exact when requested km/px is already >= native (clamp is a no-op)
# =====================================================================================================================
dy3, dx3 = D3.G3.sheet_geom(ET_SLUG).step_at(ET_CY, ET_CX)
coarser3 = max(abs(dy3), abs(dx3))
requested3 = coarser3 + 1.0        # deliberately already coarser than native -> the F101 floor is a no-op
footprint3 = 150.0

proof3_before = D3.unchanged_height_proof([ET_HEIGHTS])

# -- v1 path: v1's own primitives called directly, exactly as plates_diagnostic_v1.py's load_model_window does it.
geo_v1 = D3.G3.sheet_geom(ET_SLUG)
z_native_v1 = np.load(ET_HEIGHTS, mmap_mode="r")
lat0_v1, lon0_v1, _ = geo_v1.forward_cells([ET_CY], [ET_CX])
lat0_v1, lon0_v1 = float(lat0_v1[0]), float(lon0_v1[0])
lat2d_v1, lon2d_v1, *_ = D3.local_latlon_grid(lat0_v1, lon0_v1, footprint3, footprint3, requested3,
                                               D3.CEAROI_KM_PER_DEG_LAT)
z2d_v1, cov_v1, *_ = D3.sample_sheet_elevation(geo_v1, z_native_v1, lat2d_v1, lon2d_v1, order=1)
rgb_v1 = np.zeros(z2d_v1.shape + (3,), np.float32)
rgb_v1[cov_v1] = D3.colorize_land(np.clip(z2d_v1[cov_v1], 0.0, None))
sh_v1 = D3.hillshade(np.where(np.isnan(z2d_v1), 0.0, z2d_v1), requested3, z_factor=1.0)
image_v1 = D3.shade_rgb(rgb_v1, sh_v1)
image_v1[~cov_v1] = np.nan

# -- v3 path: render_model_window (the clamp is a no-op here since requested3 >= native coarser).
w3 = D3.render_model_window(ET_SLUG, ET_CY, ET_CX, ET_HEIGHTS, footprint3, requested3)
assert w3["km_per_px"] == requested3, f"PROOF3 FAILED: v3 clamped a request already >= native ({w3['km_per_px']} != {requested3})"
rgb_v3 = np.zeros(w3["z"].shape + (3,), np.float32)
rgb_v3[w3["coverage"]] = D3.colorize_land(np.clip(w3["z"][w3["coverage"]], 0.0, None))
sh_v3 = D3.hillshade(np.where(np.isnan(w3["z"]), 0.0, w3["z"]), w3["km_per_px"], z_factor=1.0)
image_v3 = D3.shade_rgb(rgb_v3, sh_v3)
image_v3[~w3["coverage"]] = np.nan

both_nan = np.isnan(image_v1) & np.isnan(image_v3)
equal_where_finite = np.array_equal(np.where(both_nan, 0.0, image_v1), np.where(both_nan, 0.0, image_v3))
bit_exact = bool(equal_where_finite and np.array_equal(np.isnan(image_v1), np.isnan(image_v3)))
proof3_after = D3.unchanged_height_proof([ET_HEIGHTS])
assert proof3_before == proof3_after, "PROOF3 FAILED: render touched the input arrays"

print(f"[proof3] requested_km_per_px={requested3:.4f} native_coarser={coarser3:.4f} "
      f"v3_used_km_per_px={w3['km_per_px']:.4f} shapes v1={image_v1.shape} v3={image_v3.shape} "
      f"np.array_equal(image)={bit_exact}")
results["proof3"] = dict(requested_km_per_px=requested3, native_coarser_km=coarser3,
                          v3_used_km_per_px=w3["km_per_px"], bit_exact=bit_exact,
                          unchanged_height_proof=proof3_before)

(OUT / "proofs_v3.json").write_text(json.dumps(results, indent=1, default=str), encoding="utf-8")
print("\nwrote", OUT / "proofs_v3.json")
print("\nSUMMARY:")
print(" proof1 km/px orig vs native:", results["proof1"]["km_per_px"])
print(" proof2 locator_overlaps_panel:", results["proof2"]["locator_overlaps_panel"], " note:", results["proof2"]["note"])
print(" proof3 bit_exact:", results["proof3"]["bit_exact"])
