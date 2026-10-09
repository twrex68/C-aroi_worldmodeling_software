"""agent_E scratch (v30 evidence, part ii): the KE-2 window (Kethara v1 field, 2859 2723 400 x 400) -- record | v29 | v30
(| the literal-spec copy v30lit): measures over the window's KE-2 cells (the run's domain & upl_type 2 & group 40001) and
their hill cells: mean rel err, e99, within 5 m of the driver's ceiling (report region_kinds_v25 final) and of upl_peak,
5-cell relief p10/50/90 vs the record, smooth share, local HI, flat-top, the model's drainage density, the texture
coherence (region cells, 10-km relief >= 150 / 400 m); the report's upland_fit_v30 rows; the plate (1:1 tinted hillshade +
a 4x hillshade zoom at physical proportions).
    python ke30.py <run> [<run> ...]"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import cearoi_erosion_v6 as E5
import cearoi_metric_v1 as M
import cearoi_native_geom_v1 as G
import plate_lib as PL
from measure import coherence_masked, drainage_density, hyps, pct, rel5
from plates import best_patch, edge

HERE = Path(__file__).resolve().parent
RUNS = HERE / "runs_ke"
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
SLUG, GRP = "kethara", 40001
y0, x0, h, w = 2859, 2723, 400, 400
s = (slice(y0, y0 + h), slice(x0, x0 + w))
F = np.load(RF / "uplift_field_20260927_v1_kethara" / "kethara_uplift_field.npz")
tm = F["upl_mean"][s].astype(np.float64); tp = F["upl_peak"][s].astype(np.float64); ug = F["upl_group"][s]; ut = F["upl_type"][s]
accf = F["acc_crit_km2"][s].astype(np.float64)
cls = np.load(RF / "partition_20260924_v17d_kethara" / "kethara_partition.npz")["cls"][s]
zr = np.load(RF / "partition_20260924_v17d_kethara" / "kethara_elev_feathered.npy", mmap_mode="r")[s].astype(np.float64)
nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{SLUG}/candidate_transform.json")
c0, cy, cx = nt.lat_affine(); WH, WW = nt.world_shape
lat = c0 + np.add.outer(cy * np.arange(y0, y0 + h, dtype=np.float64), cx * np.arange(x0, x0 + w, dtype=np.float64))
geom = E5.geom_from_affine(nt.jacobian(), (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG, (360.0 / WW) * M.KM_PER_DEG, lat)
gyy = float(np.asarray(geom["gyy"]).mean()); gxx = float(np.asarray(geom["gxx"]).mean())
seeds = np.isin(cls, (0, 1, 2)); seeds[0, :] = seeds[-1, :] = seeds[:, 0] = seeds[:, -1] = True
inner = np.zeros((h, w), bool); inner[10:-10, 10:-10] = True
names = sys.argv[1:]
dom = np.load(RUNS / names[0] / f"{SLUG}_lem_domain.npy")
reg = dom & (ut == 2) & (ug == GRP)
rh = reg & (cls == 6)
walls = {}
for ln in (RUNS / "walltimes.txt").read_text(encoding="utf-8").splitlines():
    p_ = ln.split()
    if len(p_) >= 5 and p_[1] == "exit":
        walls[p_[0]] = int(p_[4])
res = dict(window=[y0, x0, h, w], group=GRP, region_px=int(reg.sum()), hill_px=int(rh.sum()), km_px_y_x=[round(gyy, 3), round(gxx, 3)], runs={})
series = [("record", zr, None)] + [(nm, np.load(RUNS / nm / f"{SLUG}_lem.npy").astype(np.float64), json.loads((RUNS / nm / "report.json").read_text(encoding="utf-8"))) for nm in names]
for nm, z, rep in series:
    r5 = rel5(z); hi = hyps(z)
    row = {}
    for lab, m in (("cells", reg), ("hills", rh)):
        mg = np.maximum(tp - tm, 1e-3); ab = m & (z > tm)
        row[lab] = dict(mean_m=round(float(z[m].mean()), 1), target_m=round(float(tm[m].mean()), 1),
                        mean_rel_err=round(abs(float(z[m].mean()) - float(tm[m].mean())) / float(tm[m].mean()), 4),
                        e99=round(float(np.percentile(((z - tm) / mg)[ab], 99)), 3) if ab.any() else None,
                        within5_field_peak=round(float((z[m] >= tp[m] - 5.0).mean()), 4),
                        relief5_p10_p50_p90=pct(r5[m]), smooth_lt10m=round(float((r5[m] < 10.0).mean()), 4),
                        hi_p50=round(float(np.median(hi[m])), 3), flat_top=round(float(((hi[m] >= 0.8) & (r5[m] < 20.0)).mean()), 4))
    row["drainage_density"], _ = drainage_density(z, seeds, geom, accf, reg & inner)
    row["coherence_150"] = coherence_masked(z, reg, gyy, gxx, 150.0); row["coherence_400"] = coherence_masked(z, reg, gyy, gxx, 400.0)
    if rep is not None:
        rr = [r_ for r_ in rep["region_kinds_v25"]["regions"] if r_["group"] == GRP][0]
        row["cells"]["within5_ceiling"] = rr["final"]["cells"]["within5_ceiling"]; row["hills"]["within5_ceiling"] = rr["final"]["hills"]["within5_ceiling"]
        row["upland_fit_v30"] = [g_ for g_ in (rep.get("upland_fit_v30") or {}).get("groups", []) if g_["group"] == GRP]
        row["v10_scale_p10_p50_p90"] = ((rep.get("uplands_v10") or {}).get("lone_cluster") or {}).get("scale_p10_p50_p90")
        row["gates_all_green"] = rep["all_green"]; row["gates_red"] = [k for k, v in rep["gates"].items() if not v]
        row["seconds"] = rep["seconds"]; row["wall_s"] = walls.get(nm)
    res["runs"][nm] = row
    c, hh = row["cells"], row["hills"]
    print(nm, "| rel err", c["mean_rel_err"], "hills", hh["mean_rel_err"], "| e99", c["e99"], "| w5 ceiling", c.get("within5_ceiling"), hh.get("within5_ceiling"),
          "| w5 peak", c["within5_field_peak"], "| r5", c["relief5_p10_p50_p90"], "hills p50", hh["relief5_p10_p50_p90"][1], "| smooth", c["smooth_lt10m"],
          "| HI", c["hi_p50"], "| dd", row["drainage_density"], "| coh150", row["coherence_150"].get("coh_p50"), "| green", row.get("gates_all_green"), "| wall", row.get("wall_s"), flush=True)
    if row.get("upland_fit_v30"):
        print("    v30:", row["upland_fit_v30"][0])
(RUNS / "ke30_measures.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
# ---- plate
dyk, dxk = gyy, gxx
panels = series
allv = np.concatenate([z[reg] for _, z, _ in panels])
lo, hi_ = float(np.percentile(allv, 1.0)) - 10.0, float(np.percentile(allv, 99.0)) + 10.0
ed = edge(reg)
py, px = best_patch(reg, rh)
G_, HEAD = 12, 74
ZX = 4; ZY = int(round(ZX * dyk / dxk)); PW, PH = 100 * ZX, 100 * ZY
n = len(panels); cw = max(w, PW)
cv = Image.new("RGB", (n * cw + (n + 1) * G_, HEAD + h + 50 + PH + 60), (245, 245, 245)); d = ImageDraw.Draw(cv)
f12, f13, f15 = PL.font(12), PL.font(13), PL.font(15)
d.text((G_, 4), f"Kethara KE-2 'hill and valley' (q0 0.35 / T 50), window y{y0} x{x0} 400 x 400 cells ({dyk:.2f} km N-S x {dxk:.2f} km E-W), Stage D only", fill=(0, 0, 0), font=f13)
d.text((G_, 20), f"row 1: 1:1 tinted hillshade, common scale {lo:.0f}-{hi_:.0f} m, light 315/45, vertical x5, magenta = region edge, cyan = zoom patch; "
                 f"row 2: hillshade only, 100 x 100 cells at 4x E-W / {ZY}x N-S (physical proportions), vertical x10", fill=(40, 40, 40), font=f12)
d.text((G_, 35), "v29 = the rollout driver (the mean-fit scale clipped at 20); v30 = the low-headroom fallback (shaped lift + the relief scaled to the peak margin); "
                 "v30lit = the spec read literally (lift + v21's p99 step and adj passes), for comparison", fill=(40, 40, 40), font=f12)
labs = {"record": "RECORD (partition elev_feathered)"}
for i, (nm, z, rep) in enumerate(panels):
    X = G_ + i * (cw + G_)
    rgb = PL.tint(z, lo, hi_) * (0.35 + 0.65 * PL.hs_aniso(z, dyk, dxk, 5.0)[..., None]); rgb[ed] = (220, 0, 200)
    cv.paste(Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)), (X, HEAD))
    d.rectangle([X + px, HEAD + py, X + px + 100, HEAD + py + 100], outline=(0, 200, 230), width=1)
    d.text((X, HEAD - 17), labs.get(nm, nm), fill=(0, 0, 0), font=f15)
    c = res["runs"][nm]["cells"]; hh = res["runs"][nm]["hills"]
    d.text((X, HEAD + h + 3), f"mean {c['mean_m']:.0f} (target {c['target_m']:.0f}), rel err {100 * c['mean_rel_err']:.1f}% (hills {100 * hh['mean_rel_err']:.1f}%), e99 {c['e99']}", fill=(20, 20, 20), font=f12)
    d.text((X, HEAD + h + 18), f"w5 ceiling {100 * (c.get('within5_ceiling') or 0):.1f}%  w5 peak {100 * c['within5_field_peak']:.1f}%  r5 p50 {c['relief5_p10_p50_p90'][1]:.0f} m (hills {hh['relief5_p10_p50_p90'][1]:.0f})", fill=(20, 20, 20), font=f12)
    d.text((X, HEAD + h + 33), f"dd {res['runs'][nm]['drainage_density']:.3f}  coh {res['runs'][nm]['coherence_150'].get('coh_p50')}  HI {c['hi_p50']:.2f}", fill=(20, 20, 20), font=f12)
    hs = PL.hs_aniso(z, dyk, dxk, 10.0)[py:py + 100, px:px + 100]
    g = 40 + 215 * hs
    rz = np.stack([g, g, g], -1); rz[ed[py:py + 100, px:px + 100]] = (220, 0, 200)
    cv.paste(Image.fromarray(np.clip(PL.up(rz, ZY, ZX), 0, 255).astype(np.uint8)), (X, HEAD + h + 55))
pth = HERE / "plates" / "plate_ke2_v29_v30_fallback.png"
cv.save(pth)
print(pth)
