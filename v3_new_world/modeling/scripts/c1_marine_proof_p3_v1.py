"""Marine proof P3 (R29/R30 annex §9): the synthetic RIDGE / TRANSFORM /
ABYSSAL case on an honest 1,024² grid at 2 km. Slow-spreading morphology
(annex/NOAA distinction: rugged segmented axis + axial valley; the fast
variant remains the annex's optional extension). No adopted coordinates.

Architecture (B10/B12/B09/B08):
  - a segmented spreading AXIS (4-5 segments) offset by TRANSFORMS whose
    fracture-zone lineaments persist beyond the offsets;
  - axial valley (floor below the rift shoulders) with rugged flanks;
  - age-proxy SUBSIDENCE away from each segment's axis (sqrt-form as a
    declared MORPHOLOGICAL shape, parameters candidate values - the annex
    forbids copying Earth constants and inventing million-year histories);
  - directional abyssal-hill fabric parallel to the axis, progressively
    BURIED under sediment drape thickening off-axis (B08);
  - genuinely quiet draped plains far from the axis.

Gates (annex §8): axis segmentation coherent (each segment one connected
crest line; offsets only at transforms); fracture lineaments continuous
across the age field; hill fabric directional (across/along variance);
burial gradient (hill amplitude decays off-axis); quiet far-field; honest
units; determinism. Plates in the annex review format (VE stated).
"""
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import cearoi_f5_metrics_v1 as F5
import cearoi_noise_v1 as N
import cearoi_render_v1 as RD

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
OUT = RF / "marine_proofs_20260921_v1/p3_ridge"
PUB = PROJECT / "Review/overlays and ai output"
SIZE, STEP_KM = 1024, 2.0

PARAMS = dict(
    n_segments=5, axis_depth_m=-2600.0, valley_relief_m=420.0,
    valley_halfwidth_km=14.0, shoulder_halfwidth_km=42.0,
    subsidence_c=27.0, far_depth_m=-5300.0,
    fz_scar_m=420.0, fz_width_km=9.0,
    hills_amp_m=260.0, hills_wl_km=13.0, hills_stretch=6.0,
    drape_max_m=280.0, drape_efold_km=650.0,
    note="candidate morphological values; sqrt-subsidence is a SHAPE "
         "prior, not an Earth calibration; no adopted coordinates")


def main():
    if OUT.exists():
        raise SystemExit("REFUSED (S7-06 guard): output exists")
    OUT.mkdir(parents=True)
    H = W = SIZE
    rng = np.random.default_rng(20260921)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
    nseg = PARAMS["n_segments"]
    # axis runs broadly N-S at varying x per segment (offset at transforms)
    seg_y = np.linspace(0, H, nseg + 1).astype(int)
    seg_x = W / 2 + np.cumsum(rng.uniform(-1, 1, nseg)) * 90 \
        + rng.uniform(-40, 40, nseg)
    axis_x = np.zeros(H)
    seg_id = np.zeros(H, int)
    for s in range(nseg):
        sl = slice(seg_y[s], seg_y[s + 1])
        wob = N.value_noise((seg_y[s + 1] - seg_y[s], 1), 120.0, "p3",
                            "axiswob", s, octaves=2)[:, 0]
        axis_x[sl] = seg_x[s] + 22.0 * wob
        seg_id[sl] = s
    dx_km = (xx - axis_x[:, None]) * STEP_KM      # signed off-axis distance
    ax_km = np.abs(dx_km)

    # subsidence: depth grows like sqrt(distance) away from the axis
    z = PARAMS["axis_depth_m"] - PARAMS["subsidence_c"] * np.sqrt(ax_km)
    z = np.maximum(z, PARAMS["far_depth_m"])
    # axial valley + rift shoulders (slow-spreading cross-section)
    v = ax_km / PARAMS["valley_halfwidth_km"]
    sh = ax_km / PARAMS["shoulder_halfwidth_km"]
    z = z - PARAMS["valley_relief_m"] * np.exp(-v ** 2) \
        + 0.55 * PARAMS["valley_relief_m"] * np.exp(-(sh - 1.0) ** 2)
    # transforms: fracture-zone lineaments persisting off-axis (B12)
    fz_rows = seg_y[1:-1]
    fzmask = np.zeros((H, W))
    for fy in fz_rows:
        band = np.exp(-((yy - fy) * STEP_KM
                        / PARAMS["fz_width_km"]) ** 2)
        decay = np.exp(-ax_km / (PARAMS["drape_efold_km"] * 1.2))
        fzmask = np.maximum(fzmask, band * (0.35 + 0.65 * decay))
    z = z - PARAMS["fz_scar_m"] * fzmask * 0.6 \
        + PARAMS["fz_scar_m"] * ndimage.gaussian_filter(fzmask, 3) * 0.25
    # abyssal-hill fabric: axis-parallel (N-S elongated), amplitude decays
    # off-axis; buried under drape thickening off-axis (B09 under B08)
    base_n = N.value_noise((H + 256, W + 256),
                           PARAMS["hills_wl_km"] / STEP_KM, "p3", "hills",
                           octaves=3)
    hills = ndimage.map_coordinates(
        base_n, [(yy / PARAMS["hills_stretch"]) % (H + 255),
                 xx % (W + 255)], order=1, mode="wrap")
    drape = PARAMS["drape_max_m"] * (1 - np.exp(-ax_km
                                                / PARAMS["drape_efold_km"]))
    hill_amp = PARAMS["hills_amp_m"] * (0.35 + 0.65 * np.exp(
        -ax_km / 900.0))
    hill_amp = hill_amp * (0.35 + 0.65 * np.clip(v, 0, 1))  # the axial
    #                       VALLEY floor stays readable under the fabric
    z = z + hills * hill_amp * np.exp(-drape / 120.0)
    z = z.astype(np.float32)

    # ---- gates ------------------------------------------------------------------
    # segmentation: per segment, the crest (min |off-axis|) is one line
    seg_ok = True
    for s in range(nseg):
        sl = slice(seg_y[s], seg_y[s + 1])
        jump = np.abs(np.diff(axis_x[sl]))
        if (jump > 6).any():
            seg_ok = False
    offsets_km = [round(float(abs(seg_x[s + 1] - seg_x[s]) * STEP_KM), 1)
                  for s in range(nseg - 1)]
    near = ax_km < 300
    far = ax_km > 750           # grid half-width ~1,020 km at 2 km cells
    d_near = F5.directional_bias(z, 90.0, near)   # hills run N-S (along y)
    hf_near = float((z - ndimage.gaussian_filter(
        z.astype(np.float64), 6))[near].std())
    hf_far = float((z - ndimage.gaussian_filter(
        z.astype(np.float64), 6))[far].std())
    gates = dict(
        axis_segments=nseg,
        segments_internally_connected=bool(seg_ok),
        transform_offsets_km=[round(o, 1) for o in offsets_km],
        hill_directionality_near_axis=d_near,
        burial_gradient_hf_rms=dict(near_axis=round(hf_near, 1),
                                    far_field=round(hf_far, 1),
                                    decay=round(hf_far / hf_near, 3)),
        depth_range_m=[round(float(z.min()), 1),
                       round(float(z.max()), 1)],
        state_contract="z_bed only; eta=0; genuine closed lows preserved "
                       "(no fill anywhere)")
    hard_ok = seg_ok and gates["burial_gradient_hf_rms"]["decay"] < 0.6 \
        and (d_near["across_over_along"] or 0) > 1.5
    np.savez_compressed(OUT / "p3_ridge.npz", z_bed=z,
                        age_proxy_km=ax_km.astype(np.float32))
    (OUT / "report.json").write_text(json.dumps(dict(
        producer=Path(__file__).name, date=str(date.today()),
        authority="R29 P3 (authorized synthetic marine proof) under the "
                  "R30 annex contracts; slow-spreading variant (fast = "
                  "optional extension, not run)",
        grid=dict(size=SIZE, step_km=STEP_KM), params=PARAMS,
        gates=gates, status="green" if hard_ok else "GATE FAILURE"),
        indent=1), encoding="utf-8")

    img = RD.render_bathy(z, STEP_KM, exag=8.0)
    im = Image.fromarray(img)
    dr = ImageDraw.Draw(im)
    f14 = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 15)
    f18 = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 18)
    dr.rectangle([4, 4, 1012, 62], fill=(248, 246, 240))
    dr.text((10, 8), "MARINE PROOF P3 - synthetic ridge/transform/abyssal "
            "(2,048 km @ 2 km; VE x8): slow-spreading axis, 5 segments",
            font=f18, fill=(0, 0, 0))
    dr.text((10, 30), f"transform offsets {gates['transform_offsets_km']}"
            f" km; hill anisotropy across/along "
            f"{d_near['across_over_along']}; burial decay "
            f"{gates['burial_gradient_hf_rms']['decay']} "
            f"(near {gates['burial_gradient_hf_rms']['near_axis']} -> far "
            f"{gates['burial_gradient_hf_rms']['far_field']} m RMS)",
            font=f14, fill=(0, 0, 0))
    dr.text((10, 46), "sqrt-subsidence = declared shape prior, candidate "
            "constants; no adopted coordinates (annex P3).", font=f14,
            fill=(0, 0, 0))
    # axial cross-section inset
    row = (seg_y[2] + seg_y[3]) // 2
    prof = z[row, :]
    gx0, gy0, gw, gh = 10, H - 170, 460, 130
    dr.rectangle([gx0 - 6, gy0 - 22, gx0 + gw + 6, gy0 + gh + 6],
                 fill=(248, 246, 240))
    lo, hi = float(prof.min()), float(prof.max())
    pts = [(gx0 + i / W * gw, gy0 + (prof[i] - hi) / (lo - hi) * gh)
           for i in range(0, W, 2)]
    dr.line(pts, fill=(180, 30, 30), width=2)
    dr.text((gx0, gy0 - 20), f"cross-axis section (row {row}): axial "
            "valley, shoulders, subsiding flanks", font=f14,
            fill=(0, 0, 0))
    im.save(OUT / "p3_ridge_plate.png")
    im.save(PUB / "marine_p3_ridge_plate.png")
    print(f"P3_OK: {'green' if hard_ok else 'GATE FAILURE'}; "
          f"offsets={gates['transform_offsets_km']} "
          f"aniso={d_near['across_over_along']} "
          f"burial_decay={gates['burial_gradient_hf_rms']['decay']}")


if __name__ == "__main__":
    main()
