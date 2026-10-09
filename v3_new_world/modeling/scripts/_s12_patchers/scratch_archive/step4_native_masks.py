#!/usr/bin/env python3
r"""worker_ALTB step4_native_masks.py -- map the display-resolution raw filled basin mask onto Alturasia's
native grid, build the terrain-snapped version (interior-candidate + valley classes, R121-2 "interior"
formula, imported unmodified from locate_interiors_v1.py / render_overview_v1.py), compute areas via
cearoi_s12_sheet_geom_v2.sheet_geom('alturasia').area_km2, and write alturasia_low_basin_mask.npz.

READ-ONLY on rf1, worker_MI, worker_MIP. Writes only under worker_ALTB/.
"""
from __future__ import annotations
import sys, json, hashlib
from pathlib import Path
import numpy as np
from scipy import ndimage

WORKSPACE = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\4a6a0a52-4611-489e-a654-373dc27d01b9\scratchpad\worker_ALTB")
WORKER_MIP_SCRIPTS = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\4a6a0a52-4611-489e-a654-373dc27d01b9\scratchpad\worker_MIP\scripts")
WORKER_MI = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\4a6a0a52-4611-489e-a654-373dc27d01b9\scratchpad\worker_MI")
SCRIPTS = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")

sys.path.insert(0, str(WORKER_MIP_SCRIPTS))
sys.path.insert(0, str(WORKER_MI))
sys.path.insert(0, str(SCRIPTS))
import render_overview_v1 as R   # noqa: E402  (fjord_mask_official, RF)
import locate_interiors_v1 as L  # noqa: E402  (CFG, constants, area_grid, load_npz_keys)
import cearoi_s12_sheet_geom_v2 as G2  # noqa: E402  (the module named in the brief, for area_km2/latlon)

OUT_DATA = WORKSPACE / "out"
SLUG = "alturasia"

mp = json.loads((OUT_DATA / "mapping_v1.json").read_text(encoding="utf-8"))
aff = mp["affine"]; S = mp["S"]; H = mp["H"]; W = mp["W"]
ax0, ax1, ay0, ay1 = aff["ax0"], aff["ax1"], aff["ay0"], aff["ay1"]

with np.load(OUT_DATA / "raw_display_mask.npz") as z:
    raw_disp = z["raw_filled"].astype(bool)
Himg, Wimg = raw_disp.shape
print("raw_disp shape", raw_disp.shape)

# --- forward map: native (y,x) -> nearest display pixel (px,py), then look up raw_disp -----------------
x_idx = np.arange(W); y_idx = np.arange(H)
px_lookup = np.clip(np.round(ax0 + ax1 * (x_idx / S)).astype(np.int64), 0, Wimg - 1)
py_lookup = np.clip(np.round(ay0 + ay1 * (y_idx / S)).astype(np.int64), 0, Himg - 1)
raw_native = raw_disp[np.ix_(py_lookup, px_lookup)]
print("raw_native True cells:", int(raw_native.sum()), "/ ", H * W)

# --- replicate the pipeline's own "interior" formula (R121-2), imported constants only ------------------
e = L.CFG[SLUG]
integ = R.RF / e["integrity"]
Z = np.load(integ / e["integrity_npy"]).astype(np.float32)
assert Z.shape == (H, W), f"shape mismatch {Z.shape} vs mapping {(H, W)}"
partd = R.RF / e["partition"]
pnpz = next(partd.glob("*_partition.npz"))
pk = L.load_npz_keys(pnpz, ["cls", "lake_id", "land_final"])
cls = pk["cls"].astype(np.uint8)
lake_id = pk.get("lake_id", np.zeros_like(cls, np.int16))
land_final = pk.get("land_final")
cfield = R.RF / e["stage_c_field"]
cnpz = next(cfield.glob("*_uplift_field.npz"))
ck = L.load_npz_keys(cnpz, ["family", "ceiling", "fjord_intensity"])
family = ck.get("family", np.zeros_like(cls))
ceiling = ck.get("ceiling", np.zeros_like(Z))
fjord_int = ck.get("fjord_intensity", np.zeros_like(Z))

area = L.area_grid(SLUG, H, W)
cell_km = np.sqrt(np.clip(area, 1e-6, None))
med_km = float(np.median(cell_km[cls != L.OCEAN])) if (cls != L.OCEAN).any() else float(np.median(cell_km))

water = np.isin(cls, list(L.WATER_CLS)) | (lake_id > 0)
land = land_final.astype(bool) if land_final is not None else ~water
land &= (Z > 0.5)

mtn_drawn = np.isin(cls, list(L.MTN_CLS))
if mtn_drawn.sum() < 0.002 * max(1, land.sum()):
    mtn = np.isin(family, list(L.MTN_FAMILY)) & (ceiling >= 2000.0) & land
else:
    mtn = mtn_drawn & land

r_mf = max(1, int(round(L.INTERIOR_MF_RADIUS_KM / med_km)))
mtn_frac = ndimage.uniform_filter(mtn.astype(np.float32), size=2 * r_mf + 1, mode="nearest")

fdx_official, fdx_present = R.fjord_mask_official(SLUG, Z.shape)
fjord_exempt = (fjord_int > 0) | fdx_official

pass_mask = np.isin(cls, list(L.PASS_CLS)) & land

interior = land & ~mtn & ~water & (mtn_frac >= L.INTERIOR_MF_THRESH) & ~pass_mask
interior |= (np.isin(cls, [L.VALLEY, L.PASS_C]) & land & ~pass_mask)
interior &= ~fjord_exempt

lab, n = ndimage.label(interior)
print(f"interior components: {n}; med_km={med_km:.4f} r_mf={r_mf} fdx_present={fdx_present}")

overlap_counts = ndimage.sum(raw_native.astype(np.int64), lab, index=np.arange(1, n + 1)) if n else np.zeros(0)
comp_sizes = ndimage.sum(np.ones_like(lab), lab, index=np.arange(1, n + 1)) if n else np.zeros(0)
overlapping = [i + 1 for i in range(n) if overlap_counts[i] > 0]
overlap_report = {int(i): dict(overlap=int(overlap_counts[i - 1]), comp_size=int(comp_sizes[i - 1]),
                                overlap_frac=round(float(overlap_counts[i - 1] / comp_sizes[i - 1]), 3))
                   for i in overlapping}
print(f"components overlapping the raw native mask at all: {len(overlapping)}")

# Many 'interior'-classified components only graze the raw outline's blocky (~S-cell) boundary by a handful
# of cells while being a much larger, clearly UNRELATED landform elsewhere (overlap_frac << 0.5: e.g. a
# 521-cell component with only 8 cells (1.5%) under the outline). Taking the WHOLE such component would
# balloon the snapped mask far past what the author drew. We only "snap to the terrain" (extend past the
# drawn line to match the real class boundary) for components that are SUBSTANTIALLY under the outline;
# components barely grazing it are excluded as unrelated, not part of this basin.
OVERLAP_FRAC_THRESHOLD = 0.5
included = [i for i in overlapping if overlap_report[i]["overlap_frac"] >= OVERLAP_FRAC_THRESHOLD]
excluded = [i for i in overlapping if overlap_report[i]["overlap_frac"] < OVERLAP_FRAC_THRESHOLD]
print(f"included (overlap_frac>={OVERLAP_FRAC_THRESHOLD}): {len(included)} components; "
      f"excluded (mostly-elsewhere, just grazing the raw boundary): {len(excluded)} components -> "
      f"{[dict(label=i, **overlap_report[i]) for i in excluded]}")

if len(included) == 0:
    print("WARNING: no 'interior' component is substantially under the raw hand-drawn mask -- the snapped "
          "mask will be EMPTY. Not inventing anything; reporting raw-only in that case.")
    snapped_native = np.zeros((H, W), bool)
else:
    snapped_native = np.isin(lab, included)

print("snapped_native True cells:", int(snapped_native.sum()))

# --- areas via the named module, per the brief -----------------------------------------------------------
geo = G2.sheet_geom(SLUG, H=H, W=W)

def area_of_mask(mask):
    ys, xs = np.where(mask)
    if ys.size == 0:
        return 0.0
    a = geo.area_km2(ys.astype(np.float64), xs.astype(np.float64))
    return float(np.sum(a))

raw_area_km2 = area_of_mask(raw_native)
snapped_area_km2 = area_of_mask(snapped_native)
print(f"AREA raw={raw_area_km2:,.1f} km2   snapped={snapped_area_km2:,.1f} km2")

def centroid_bbox(mask):
    ys, xs = np.where(mask)
    if ys.size == 0:
        return None
    cy, cx = float(ys.mean()), float(xs.mean())
    lat_c, lon_c = geo.latlon(np.array([cy]), np.array([cx]))
    y0, y1, x0, x1 = int(ys.min()), int(ys.max()), int(xs.min()), int(xs.max())
    corners_y = np.array([y0, y0, y1, y1], float); corners_x = np.array([x0, x1, x0, x1], float)
    lat_c4, lon_c4 = geo.latlon(corners_y, corners_x)
    return dict(centroid_yx=[cy, cx], centroid_latlon=[float(lat_c[0]), float(lon_c[0])],
                bbox_yx=[y0, y1, x0, x1],
                bbox_corners_latlon=[[float(a), float(b)] for a, b in zip(lat_c4, lon_c4)])

raw_geo = centroid_bbox(raw_native)
snap_geo = centroid_bbox(snapped_native)
print("raw centroid/bbox:", raw_geo)
print("snapped centroid/bbox:", snap_geo)

# --- landmark residuals pulled in from step2 (for the json payload) --------------------------------------
verify = json.loads((OUT_DATA / "verify_v1.json").read_text(encoding="utf-8")) if (OUT_DATA / "verify_v1.json").exists() else {}
closefill = json.loads((OUT_DATA / "close_fill_v1.json").read_text(encoding="utf-8")) if (OUT_DATA / "close_fill_v1.json").exists() else {}

payload = dict(
    slug=SLUG, native_shape=[H, W],
    mapping=dict(method="matplotlib transData of worker_MIP/render_overview_v1.render() (unmodified, "
                 "imported), captured via a monkeypatched plt.close in OUR driver script, corrected for "
                 "matplotlib's post-savefig dpi restore using the exact dpi kwarg captured via a monkeypatched "
                 "Figure.savefig; S=downsample factor, ny/nx=downsampled grid; affine px=ax0+ax1*(x/S), "
                 "py=ay0+ay1*(y/S)", affine=aff, S=S, ny=mp["ny"], nx=mp["nx"],
                 regen_plate_sha256=mp["regen_plate_sha256"]),
    landmark_residuals=verify.get("landmarks"),
    non_orange_diff_regen_vs_author=verify.get("non_orange_diff"),
    orange_outline=dict(orange_px_all_colour_matches=closefill.get("orange_px_all"),
                         line_px_used=closefill.get("line_px_used"),
                         line_px_excluded_as_furniture_or_flecks=closefill.get("line_px_excluded_as_furniture_or_flecks"),
                         closing_radius_px=closefill.get("closing_radius_px"),
                         n_enclosed_components_after_closing=closefill.get("n_enclosed_components"),
                         chosen_area_px=closefill.get("chosen_area_px"), raw_filled_display_px=closefill.get("raw_filled_px")),
    raw_mask=dict(native_true_cells=int(raw_native.sum()), area_km2=round(raw_area_km2, 1), **(raw_geo or {})),
    snapped_mask=dict(native_true_cells=int(snapped_native.sum()), area_km2=round(snapped_area_km2, 1),
                       n_interior_components_total=int(n), n_components_overlapping_at_all=len(overlapping),
                       n_components_included=len(included), n_components_excluded_as_unrelated=len(excluded),
                       overlap_frac_threshold=OVERLAP_FRAC_THRESHOLD,
                       included_component_labels={int(i): overlap_report[i] for i in included},
                       excluded_component_labels={int(i): overlap_report[i] for i in excluded},
                       **(snap_geo or {})),
    terrain_snap_method="union of connected components of the R121-2 'interior' boolean field (land & ~mtn & "
                        "~water & mtn_frac>=0.45 within 30km, class VALLEY/PASS_C, minus fjord-exempt and "
                        "pass cells -- locate_interiors_v1.py / render_overview_v1.py's own formula, imported "
                        "constants, not reimplemented thresholds) whose overlap with the raw native mask is "
                        ">=50% of that component's own area (components that only graze the raw mask's blocky "
                        "~S-cell boundary by a small fraction of their own much larger, unrelated extent are "
                        "excluded -- see excluded_component_labels).",
    unexpected_finding="Within the RAW mask, partition cls is 67.9% MARGIN (foothill/hinterland, R91), 27.2% "
                        "RANGE, 2.6% PASS_C, 2.2% VALLEY -- 0% PLAIN. The visually flat basin floor is MARGIN "
                        "class, not PLAIN. The 'interior-candidate' field (mtn_frac>=0.45 within 30km) only "
                        "keeps MARGIN cells close enough to the surrounding range, so the snapped mask traces a "
                        "RING at the mountain foot, not the open floor (confirmed visually in the confirmation "
                        "plate zoom). A plain class-membership flood-fill of MARGIN+VALLEY+PASS_C (without the "
                        "mountain-proximity test) was tried and rejected: sheet-wide it is one 450-component "
                        "set, and the component touching this basin is 799,702 cells (vs this basin's raw mask "
                        "of 223,656 cells) because MARGIN hinterland is contiguous out through mountain passes "
                        "into other valleys -- using it whole would badly overshoot 'this basin'.",
)
(OUT_DATA / "mask_report_v1.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")

npz_path = WORKSPACE / "alturasia_low_basin_mask.npz"
meta_json = json.dumps(payload, indent=2)
np.savez_compressed(npz_path, raw=raw_native.astype(np.uint8), snapped=snapped_native.astype(np.uint8),
                    meta_json=np.array(meta_json))
sha = hashlib.sha256(npz_path.read_bytes()).hexdigest()
print("wrote", npz_path, "sha256", sha)
(OUT_DATA / "npz_sha256.txt").write_text(sha, encoding="utf-8")

# small arrays needed by the confirmation plate step, saved compactly (avoid reloading the big native data)
Zthumb_S = mp["S"]
Zd = Z[::Zthumb_S, ::Zthumb_S]
landd = land[::Zthumb_S, ::Zthumb_S]
rawd = ndimage.maximum_filter(raw_native.astype(np.uint8), size=Zthumb_S)[::Zthumb_S, ::Zthumb_S] > 0
snapd = ndimage.maximum_filter(snapped_native.astype(np.uint8), size=Zthumb_S)[::Zthumb_S, ::Zthumb_S] > 0
np.savez_compressed(OUT_DATA / "plate_inputs.npz", Zd=Zd.astype(np.float32), landd=landd.astype(np.uint8),
                    rawd=rawd.astype(np.uint8), snapd=snapd.astype(np.uint8))
print("wrote", OUT_DATA / "plate_inputs.npz", "Zd shape", Zd.shape)
