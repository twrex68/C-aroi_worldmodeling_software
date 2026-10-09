"""2d proof plate: long-profile (trunk + child, before/after, showing junction inheritance) and one cross-section
at the trunk's mouth (checking for a U-shape), per district."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
sys.path.insert(0, str(RET / "code"))
import carve_lib as CV
import plate_lib_ret as PL


def robust_load(path, attempts=8):
    last_err = None
    for _ in range(attempts):
        try:
            with open(path, "r", encoding="utf-8") as fh:
                return json.loads(fh.read())
        except json.JSONDecodeError as e:
            last_err = e
    raise last_err


pairs = json.loads((RET / "code" / "r136_2d_pairs.json").read_text(encoding="utf-8"))
OUT_CARVE = RET / "carves" / "r136_2d_final"


def sample_along(poly, z, step_km):
    pts = np.array([[p["y"], p["x"]] for p in poly])
    seg = np.hypot(np.diff(pts[:, 0]), np.diff(pts[:, 1])) * step_km
    cum = np.concatenate([[0.0], np.cumsum(seg)])
    vals = [z[int(round(p[0])), int(round(p[1]))] if 0 <= int(round(p[0])) < z.shape[0] and 0 <= int(round(p[1])) < z.shape[1] else np.nan for p in pts]
    return cum, np.array(vals)


def make_plate(district, trunk_id, child_id, lem_dir, slug, step_km, control):
    by_id = {f["id"]: f for f in control["features"]}
    trunk, child = by_id[trunk_id], by_id[child_id]
    base = np.load(lem_dir / f"{slug}_lem.npy").astype(np.float32)
    trunk_glacial = np.load(OUT_CARVE / f"out_{trunk_id}" / f"{slug}_glacial.npy")
    child_glacial = np.load(OUT_CARVE / f"out_{child_id}" / f"{slug}_glacial.npy")

    cum_t, before_t = sample_along(trunk["centreline_native"], base, step_km)
    _, after_t = sample_along(trunk["centreline_native"], trunk_glacial, step_km)
    cum_c, before_c = sample_along(child["centreline_native"], base, step_km)
    _, after_c = sample_along(child["centreline_native"], child_glacial, step_km)

    W, H = 1400, 900
    img = Image.new("RGB", (W, H), (255, 255, 255))
    dr = ImageDraw.Draw(img)
    PAD_L, PAD_R, PAD_T, PAD_B = 90, 40, 60, 260
    plot_w, plot_h = W - PAD_L - PAD_R, H - PAD_T - PAD_B

    all_len = max(cum_t.max(), cum_c.max() + child["r136_2c"]["junction_arc_km"])
    all_vals = np.concatenate([before_t, after_t, before_c, after_c])
    ymin, ymax = np.nanmin(all_vals) - 20, np.nanmax(all_vals) + 20

    def to_xy(km, val):
        px = PAD_L + (km / all_len) * plot_w
        py = PAD_T + (1 - (val - ymin) / (ymax - ymin)) * plot_h
        return px, py

    dr.rectangle([PAD_L, PAD_T, PAD_L + plot_w, PAD_T + plot_h], outline=(0, 0, 0))
    # trunk: plotted from its own km=0 (mouth)
    dr.line([to_xy(k, v) for k, v in zip(cum_t, before_t)], fill=(150, 150, 150), width=2)
    dr.line([to_xy(k, v) for k, v in zip(cum_t, after_t)], fill=(30, 100, 220), width=3)
    # child: offset so its OWN km=0 (junction end, i.e. its LAST point) lines up at the trunk's junction arc km
    junc_km = child["r136_2c"]["junction_arc_km"]
    child_total = cum_c.max()
    child_km_offset = junc_km - (child_total - cum_c)  # so child's last point (junction) sits at junc_km
    dr.line([to_xy(k, v) for k, v in zip(child_km_offset, before_c)], fill=(200, 160, 160), width=2)
    dr.line([to_xy(k, v) for k, v in zip(child_km_offset, after_c)], fill=(220, 30, 180), width=3)
    # mark junction
    jx, jy = to_xy(junc_km, after_t[int(np.argmin(np.abs(cum_t - junc_km)))])
    dr.ellipse([jx - 6, jy - 6, jx + 6, jy + 6], outline=(0, 150, 0), width=3)
    # target depth reference lines
    t2c = trunk["r136_2c"]; c2c = child["r136_2c"]
    dr.text((PAD_L + 10, PAD_T + 10), f"{district}: {trunk_id} (blue, mouth depth target {t2c['mouth_depth_below_receiving_m']}m "
                                        f"below receiving={t2c['receiving_level_m']}m) + {child_id} (magenta, inherited "
                                        f"junction depth target {c2c['mouth_depth_below_receiving_m']}m)", fill=(0, 0, 0), font=PL.FONT_B)
    dr.text((PAD_L + 10, PAD_T + 32), "grey/pink = BEFORE (Stage-D baseline), blue/magenta = AFTER (carved). Green circle = the junction station.", fill=(0, 0, 0), font=PL.FONT)

    # axis labels
    for frac in (0, 0.25, 0.5, 0.75, 1.0):
        km = frac * all_len
        px, _ = to_xy(km, ymin)
        dr.text((px - 10, PAD_T + plot_h + 4), f"{km:.0f}km", fill=(0, 0, 0), font=PL.FONT)
    for frac in (0, 0.25, 0.5, 0.75, 1.0):
        val = ymin + frac * (ymax - ymin)
        _, py = to_xy(0, val)
        dr.text((5, py - 6), f"{val:.0f}m", fill=(0, 0, 0), font=PL.FONT)

    # ---- cross-section at the trunk's mouth ----
    poly = np.array([[p["y"], p["x"]] for p in trunk["centreline_native"]])
    p0, p1 = poly[0], poly[1] if len(poly) > 1 else poly[0]
    tang = p1 - p0
    tang = tang / (np.linalg.norm(tang) + 1e-9)
    perp = np.array([-tang[1], tang[0]])
    n_half = 25
    offsets = np.arange(-n_half, n_half + 1)
    xs_cross = p0[0] + perp[0] * offsets
    ys_cross = p0[1] + perp[1] * offsets

    def sample_xy(z, ys, xs):
        out = []
        for y, x in zip(ys, xs):
            iy, ix = int(round(y)), int(round(x))
            if 0 <= iy < z.shape[0] and 0 <= ix < z.shape[1]:
                out.append(z[iy, ix])
            else:
                out.append(np.nan)
        return np.array(out)

    cross_before = sample_xy(base, xs_cross, ys_cross)
    cross_after = sample_xy(trunk_glacial, xs_cross, ys_cross)

    CY0 = PAD_T + plot_h + 90
    CH = 140
    cmin = np.nanmin(np.concatenate([cross_before, cross_after])) - 10
    cmax = np.nanmax(np.concatenate([cross_before, cross_after])) + 10
    dr.text((PAD_L, CY0 - 20), "Cross-section at the trunk's mouth (perpendicular to flow) -- checking for a U shape:", fill=(0, 0, 0), font=PL.FONT_B)

    def cx(i):
        return PAD_L + (i / (len(offsets) - 1)) * plot_w

    def ccy(v):
        return CY0 + CH - (v - cmin) / max(cmax - cmin, 1e-6) * CH

    dr.line([(cx(i), ccy(v)) for i, v in enumerate(cross_before)], fill=(150, 150, 150), width=2)
    dr.line([(cx(i), ccy(v)) for i, v in enumerate(cross_after)], fill=(30, 100, 220), width=3)
    dr.rectangle([PAD_L, CY0, PAD_L + plot_w, CY0 + CH], outline=(0, 0, 0))

    PL.draw_legend(dr, PAD_L, CY0 + CH + 20, [
        ((150, 150, 150), "BEFORE (baseline)", "line"), ((30, 100, 220), "AFTER trunk (carved)", "line"),
        ((220, 30, 180), "AFTER child/branch (carved)", "line"), ((0, 150, 0), "junction station", "outline"),
    ])

    out_path = RET / "plates" / f"PLATE_{district}_2d_profile_proof.png"
    img.save(out_path)
    import hashlib
    print(f"[{district}] wrote {out_path} {hashlib.sha256(out_path.read_bytes()).hexdigest()}")


lp_control = robust_load(RET / "controls" / "control_LPF-b1_full.json")
kt_control = robust_load(RET / "controls" / "control_KTF-b1_full.json")
lp_step = 0.5 * (lp_control["mean_step_km"]["dy"] + lp_control["mean_step_km"]["dx"])
kt_step = 0.5 * (kt_control["mean_step_km"]["dy"] + kt_control["mean_step_km"]["dx"])

make_plate("LP", pairs["LP"][0], pairs["LP"][1], RET / "cropped_lem" / "lp_cropped", "lp", lp_step, lp_control)
make_plate("KT", pairs["KT"][0], pairs["KT"][1], RET / "cropped_lem" / "kt_cropped", "kal_torith", kt_step, kt_control)


def make_lake_draining_plate(trunk_id, lem_dir, slug, step_km, control):
    by_id = {f["id"]: f for f in control["features"]}
    trunk = by_id[trunk_id]
    t2c = trunk["r136_2c"]
    base = np.load(lem_dir / f"{slug}_lem.npy").astype(np.float32)
    glacial = np.load(OUT_CARVE / f"out_{trunk_id}" / f"{slug}_glacial.npy")
    cum, before = sample_along(trunk["centreline_native"], base, step_km)
    _, after = sample_along(trunk["centreline_native"], glacial, step_km)

    W, H = 1200, 600
    img = Image.new("RGB", (W, H), (255, 255, 255))
    dr = ImageDraw.Draw(img)
    PAD_L, PAD_R, PAD_T, PAD_B = 90, 40, 90, 60
    plot_w, plot_h = W - PAD_L - PAD_R, H - PAD_T - PAD_B
    ymin, ymax = min(np.nanmin(before), np.nanmin(after)) - 10, max(np.nanmax(before), np.nanmax(after)) + 10

    def to_xy(km, val):
        px = PAD_L + (km / cum.max()) * plot_w
        py = PAD_T + (1 - (val - ymin) / (ymax - ymin)) * plot_h
        return px, py

    dr.rectangle([PAD_L, PAD_T, PAD_L + plot_w, PAD_T + plot_h], outline=(0, 0, 0))
    dr.line([to_xy(k, v) for k, v in zip(cum, before)], fill=(150, 150, 150), width=2)
    dr.line([to_xy(k, v) for k, v in zip(cum, after)], fill=(30, 160, 230), width=3)
    lake_y_line = to_xy(0, t2c["receiving_level_m"])[1]
    dr.line([(PAD_L, lake_y_line), (PAD_L + plot_w, lake_y_line)], fill=(0, 150, 0), width=1)
    dr.text((PAD_L + plot_w - 220, lake_y_line - 18), f"lake level {t2c['receiving_level_m']:.1f}m", fill=(0, 150, 0), font=PL.FONT)
    dr.text((PAD_L + 10, 10), f"LP lake-draining demo: {trunk_id} (mouth depth target {t2c['mouth_depth_below_receiving_m']}m "
                                f"BELOW lake level {t2c['receiving_level_m']}m, i.e. target abs elev {t2c['mouth_abs_elevation_m']}m)",
            fill=(0, 0, 0), font=PL.FONT_B)
    dr.text((PAD_L + 10, 32), "grey = BEFORE (baseline), blue = AFTER (carved). Green line = the lake's own surface level.", fill=(0, 0, 0), font=PL.FONT)
    for frac in (0, 0.5, 1.0):
        km = frac * cum.max()
        px, _ = to_xy(km, ymin)
        dr.text((px - 10, PAD_T + plot_h + 4), f"{km:.0f}km", fill=(0, 0, 0), font=PL.FONT)
    for frac in (0, 0.5, 1.0):
        val = ymin + frac * (ymax - ymin)
        _, py = to_xy(0, val)
        dr.text((5, py - 6), f"{val:.0f}m", fill=(0, 0, 0), font=PL.FONT)
    out_path = RET / "plates" / "PLATE_LP_lakedraining_profile_proof.png"
    img.save(out_path)
    import hashlib
    print("wrote", out_path, hashlib.sha256(out_path.read_bytes()).hexdigest())


make_lake_draining_plate("LP_trunk_771", RET / "cropped_lem" / "lp_cropped", "lp", lp_step, lp_control)
