"""agent_E scratch (v27 evidence): one island window, record | v26 | v27 (both with the Q6 line incl. --upland-peak-fit),
agent_F's island measures (measure_window.measures: the contract cells of the inventory body; L = the cell's upl_peak =
its block level; cover = share of the island's area with |z - L| <= 0.15 L; at-ceiling = z >= upl_peak - 5 m, the field's
peak; over-level = z > upl_peak + 0.5) plus the ratios to L, the share within 5 m of the driver's new ceiling (report
island_peak_fit_v27) and the gates; the plate with a W-E transect through the first block centre.
    python isl27.py <slug> <body> <y0> <x0> <h> <w> <field dir> <v26 run> <v27 run> <out prefix>"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

sys.path.insert(0, r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\4a6a0a52-4611-489e-a654-373dc27d01b9\scratchpad\agent_F")
import measure_window as MW  # noqa: E402  (agent_F's measures, tint and fonts)
import cearoi_sheet_geom_v2 as SG  # noqa: E402

HERE = Path(__file__).resolve().parent
RUNS = HERE / "runs_isl"
slug, body = sys.argv[1], int(sys.argv[2])
y0, x0, h, w = (int(v) for v in sys.argv[3:7])
fld, r26, r27, outp = Path(sys.argv[7]), sys.argv[8], sys.argv[9], sys.argv[10]
sw = (slice(y0, y0 + h), slice(x0, x0 + w))
P = np.load(MW.RF / MW.PART[slug] / f"{slug}_partition.npz")
cls_f, lake_f = P["cls"], P["lake_id"]
land = ~np.isin(cls_f, (0, 1, 2, 3)) & (lake_f == 0)
lab, _ = ndimage.label(land, np.ones((3, 3), bool))
isl = lab[sw] == body
water = np.isin(cls_f[sw], (0, 1, 2)) | (lake_f[sw] > 0)
zrec = np.load(MW.RF / MW.PART[slug] / f"{slug}_elev_feathered.npy", mmap_mode="r")[sw].astype(np.float64)
del lab, land, P
F = np.load(fld / f"{slug}_uplift_field.npz")
ug = F["upl_group"][sw]; up = F["upl_peak"][sw].astype(np.float64); um = F["upl_mean"][sw].astype(np.float64)
tab = json.loads((fld / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))
row = next(r for r in tab["uplands_v9"]["island_contract_v18"]["list"] if r["body"] == body)
grp = 25000 + body
cc = isl & (ug == grp)
core = cc & (um >= up - 0.5)
mem = np.where(cc, (um - zrec) / np.maximum(up - zrec, 1.0), 0.0)
geo = SG.sheet_geom(slug)
Wf = F["upl_type"].shape[1]
ar = np.repeat(np.asarray(geo.area_km2(np.arange(y0, y0 + h), np.full(h, Wf / 2.0)), np.float64)[:, None], w, 1)
dy_km, dx_km = geo.mean_step_km()
dcore = ndimage.distance_transform_edt(~core, sampling=(dy_km, dx_km)) if core.any() else np.zeros(isl.shape)
Lf = np.where(cc, up, 1.0)
Lg = float(up[cc].max())
res = dict(slug=slug, body=body, name=row.get("name"), gazetteer_id=row.get("gazetteer_id"), window=[y0, x0, h, w], group=grp, level_m=round(Lg, 1),
           block_levels_m=row.get("block_levels_m"), texture=row.get("texture"), size_bin=row.get("size_bin"), plateau_class_m=row.get("plateau_class_m"),
           contract_cells=int(cc.sum()), core_cells=int(core.sum()), runs={})
series = [("record", zrec, None)]
for nm in (r26, r27):
    series.append((nm, np.load(RUNS / nm / f"{slug}_lem.npy").astype(np.float64), json.loads((RUNS / nm / "report.json").read_text(encoding="utf-8"))))
for nm, z, rep in series:
    m_ = MW.measures(z, zrec, isl, cc, core, Lf, up, ar, dcore, mem)
    m_.update(mean_over_L=round(m_["mean_m"] / Lg, 3), p99_over_L=round(m_["p99_m"] / Lg, 3), max_over_L=round(m_["max_m"] / Lg, 3))
    if rep is not None:
        m_["gates_all_green"] = rep.get("all_green"); m_["gates_red"] = [k for k, v in (rep.get("gates") or {}).items() if not v]
        m_["seconds"] = rep.get("seconds")
        gi = [g for g in ((rep.get("island_peak_fit_v27") or {}).get("groups") or []) if g["group"] == grp]
        if gi:
            m_["v27_group"] = gi[0]
        m_["island_fit_v10"] = (rep.get("uplands_v10") or {}).get("island")
    res["runs"][nm] = m_
(Path(outp + ".json")).write_text(json.dumps(res, indent=1), encoding="utf-8")
for nm, m_ in res["runs"].items():
    print(nm, {k: m_.get(k) for k in ("mean_m", "p99_m", "max_m", "mean_over_L", "p99_over_L", "max_over_L", "cover_within15_share_of_island", "at_ceiling_share",
                                      "over_level_share", "relief5_p50_core_m", "relief5_p50_slopes_m", "core_survival_ge085", "gates_all_green", "gates_red")})
    if m_.get("v27_group"):
        print("   v27 group:", m_["v27_group"])
# ---- plate: record | v26 | v27 (1:1 native cells, fixed light, tint 0-3000 m), the transect W-E through the first block centre
z26, z27 = series[1][1], series[2][1]
ims = [MW.tint_shade(np.where(water, 0, v), water, dy_km, dx_km, 3000.0) for v in (zrec, z26, z27)]
labs = ["record (Stage G feathered)", f"v26 (Q6 line): the v10 island knee under upl_peak", f"v27 (Q6 line): island peak fit, cap' = L + {0.15:.2f} (L - base)"]
ty = int(row["centres_yx"][0][0]) - y0
for im in ims:
    im[ty, ::2, :] = (255, 0, 0)
pad, hdr, th = 8, 76, 260
pw = max(w, 360)
Wc = max(3 * (pw + pad) + pad, 1150)
cv = Image.new("RGB", (Wc, hdr + h + 24 + th + 40), (250, 250, 250)); d = ImageDraw.Draw(cv)
d.text((pad, 6), f"{slug} body {body} {row.get('gazetteer_id')} {row.get('name') or ''}: {row.get('size_bin')}, class {row['plateau_class_m']:.0f} m, level {Lg:.0f} m "
                 f"(blocks {', '.join(f'{v:.0f}' for v in row['block_levels_m'])}), texture {row.get('texture')}; Stage C v18 contract field (agent_F FINAL_*_on)", font=MW.F15, fill=(0, 0, 0))
a6, a7 = res["runs"][r26], res["runs"][r27]
d.text((pad, 28), f"v26: mean/p99/max {a6['mean_over_L']:.2f}/{a6['p99_over_L']:.2f}/{a6['max_over_L']:.2f} L, cover +-15% {a6['cover_within15_share_of_island']:.2f}, at field peak {100 * a6['at_ceiling_share']:.1f}%, above L {100 * a6['over_level_share']:.1f}%, "
                  f"core relief5 {a6['relief5_p50_core_m']:.0f} m", font=MW.F13, fill=(0, 0, 0))
d.text((pad, 44), f"v27: mean/p99/max {a7['mean_over_L']:.2f}/{a7['p99_over_L']:.2f}/{a7['max_over_L']:.2f} L, cover +-15% {a7['cover_within15_share_of_island']:.2f}, at field peak {100 * a7['at_ceiling_share']:.1f}%, above L {100 * a7['over_level_share']:.1f}%, "
                  f"core relief5 {a7['relief5_p50_core_m']:.0f} m; gates v26 {'GREEN' if a6.get('gates_all_green') else 'RED'}, v27 {'GREEN' if a7.get('gates_all_green') else 'RED'}", font=MW.F13, fill=(0, 0, 0))
d.text((pad, 60), f"native cells 1:1 ({dy_km:.2f} x {dx_km:.2f} km), light 315/45, tint 0-3000 m; red line = the transect (row {ty + y0}); Stage D only; agent_E scratch", font=MW.F13, fill=(90, 90, 90))
for i, (im, lb) in enumerate(zip(ims, labs)):
    xo = pad + i * (pw + pad)
    cv.paste(Image.fromarray(im), (xo, hdr + 16)); d.text((xo, hdr), lb, font=MW.F13, fill=(0, 0, 0))
ty0 = hdr + h + 24; x_a, x_b = pad + 40, Wc - pad - 10
g27 = a7.get("v27_group") or {}
capL = g27.get("cap_m", Lg)
zmx = max(float(max(zrec[ty].max(), z26[ty].max(), z27[ty].max())), capL) * 1.08


def yy(v):
    return ty0 + th - (v / zmx) * th


xs = np.linspace(x_a, x_b, w)
d.rectangle([x_a, ty0, x_b, ty0 + th], outline=(160, 160, 160))
for lv, col, nm in ((capL, (150, 0, 150), "cap'"), (Lg, (0, 120, 0), "level L"), (0.85 * Lg, (0, 170, 90), "0.85 L")):
    d.line([(x_a, yy(lv)), (x_b, yy(lv))], fill=col, width=1); d.text((x_b - 110, yy(lv) - 14), f"{nm} {lv:.0f}", font=MW.F13, fill=col)
for v, col in ((zrec, (120, 120, 120)), (z26, (30, 90, 200)), (z27, (210, 40, 30))):
    vv = np.where(water[ty], 0.0, v[ty])
    d.line(list(zip(xs.tolist(), [yy(q) for q in vv])), fill=col, width=2)
d.text((x_a, ty0 + th + 6), "transect (W->E): grey record, blue v26, red v27; y 0 - %.0f m" % zmx, font=MW.F13, fill=(0, 0, 0))
cv.save(outp + ".png")
print("wrote", outp + ".png")
