"""Agent K: the FEATHER FIX test (R86-1's 2x on the world islands: the local weight w < 0.5 on 52% of the island shore).
Four variants on the group frame, from the SAME pre-feather outline (outline_group_run3/island_pre):
  V0  core v3 (production: l3_shoreline_feather_v4 -> cearoi_shore_feather_v3), octave floor 4 px  (= the outline run)
  V1  core v3, octave floor 8 km (the 4-px floor of the ~2 km continent sheets, in physical units)
  V2  core v4 (neck-only thin holds; the core l3_lake_lobe_v1/v2 use), octave floor 4 px
  V3  core v4, octave floor 8 km
The noise per island is the outline producer's (its bbox + 100 km, seeded <slug>/shore_feather_v3/<lam m>, each cell the
nearest island's), so V0 must reproduce the outline run's island_post bit-exactly (checked). Measured per variant:
  the weight distribution on the shore (the core's own w = smoothstep(distance to the holds / T), captured by wrapping
  the core's module-level smoothstep; the last round), the realized coast displacement (the signed distance from each OLD
  shore pixel to the NEW shoreline, km; RMS / p95 / p99 / max), the field's unattenuated RMS (A_peak tanh(A_rms n / A_peak)),
  topology (rounds, violations, extra holds), the areas per island, the coast lengths.
    python k40_feather_fix.py <outline run dir> <frame.json> <out dir>"""
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
from scipy import ndimage

PROJECT = Path(os.environ.get("CEAROI_PROJECT", r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding"))
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import cearoi_seeds_v1 as SS  # noqa: E402
import cearoi_shore_feather_v3 as SF3  # noqa: E402
import cearoi_shore_feather_v4 as SF4  # noqa: E402
import cearoi_s12_sheet_geom_v2 as SG2  # noqa: E402

RUN, FRAME, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
OUT.mkdir(parents=True, exist_ok=True)
SEED = 20260918
WORLD_CELL_KM = 360.0 / 8192 * 183.416
A_RMS = 2.0 * 0.25 * WORLD_CELL_KM
A_PEAK = 2.0 * A_RMS
LAM_MAX = 80.0
SLUG = {1: "w_isl_01_titha", 2: "w_isl_02", 3: "w_isl_03", 5: "w_isl_05_mon_alar", 6: "w_isl_06"}
S8 = np.ones((3, 3), bool)
S4 = ndimage.generate_binary_structure(2, 1)

rec = json.loads(FRAME.read_text(encoding="utf-8"))
g = SG2.sheet_geom(rec["slug"], frame=FRAME)
H, W = g.H, g.W
my, mx = g.mean_step_km()
area_r = np.asarray(g.area_km2(np.arange(H, dtype=np.float64), np.zeros(H)), np.float64)
dy_r = np.array([g.step_at(float(r), 0.0)[0] for r in range(H)])
dx_r = np.array([g.step_at(float(r), 0.0)[1] for r in range(H)])
z = np.load(RUN / "outline.npz")
pre = z["island_pre"]
post_ref = z["island_post"]


def octave_noise_km(shape, step_yx_km, lam_max_km, rng_for, floor_km):
    """cearoi_shore_feather_v3.octave_noise with the floor in km (the same octave seeds and filters)."""
    dy, dx = step_yx_km
    lams = []
    lam = float(lam_max_km)
    while lam >= floor_km - 1e-9:
        lams.append(lam)
        lam /= 2.0
    out = np.zeros(shape, np.float32)
    for lam in lams:
        wn = rng_for(lam).standard_normal(shape, dtype=np.float32)
        gg = ndimage.gaussian_filter(wn, (lam / 4.0 / dy, lam / 4.0 / dx))
        s = float(gg.std())
        if s > 0:
            out += ((lam / lams[0]) ** SF3.SPEC_EXP / s) * gg
    s = float(out.std())
    return (out / s if s > 0 else out), lams


def noise_field(floor):
    noise = np.zeros((H, W), np.float32)
    best = np.full((H, W), np.inf, np.float32)
    lams_used = None
    for iid, slug in SLUG.items():
        m = pre == iid
        ys, xs = np.nonzero(m)
        sl = (slice(max(0, ys.min() - 100), min(H, ys.max() + 101)), slice(max(0, xs.min() - 100), min(W, xs.max() + 101)))
        rf = (lambda lam, s_=slug: SS.rng(SEED, s_, "shore_feather_v3", int(round(lam * 1000))))
        if floor is None:
            nz, lams = SF3.octave_noise(m[sl].shape, (my, mx), LAM_MAX, rf)
        else:
            nz, lams = octave_noise_km(m[sl].shape, (my, mx), LAM_MAX, rf, floor)
        lams_used = lams
        dist = ndimage.distance_transform_edt(~m[sl]).astype(np.float32)
        take = dist < best[sl]
        noise[sl] = np.where(take, nz, noise[sl])
        best[sl] = np.where(take, dist, best[sl])
    return noise, lams_used


def signed_phi(land):
    """the core's signed distance (km): water > 0, land < 0, shore between pixel centres (half-pixel offset)."""
    water = ~land
    dW = ndimage.distance_transform_edt(water, sampling=(my, mx))
    dL = ndimage.distance_transform_edt(land, sampling=(my, mx))
    half = 0.5 * 0.5 * (my + mx)
    return np.where(water, dW - half, -(dL - half))


def crofton(mask):
    m = mask.astype(np.int8)
    v = np.abs(np.diff(m, axis=0)); h = np.abs(np.diff(m, axis=1))
    dxm = 0.5 * (dx_r[:-1] + dx_r[1:])
    return float((v.sum(axis=1) * dxm).sum() + (h.sum(axis=1) * dy_r).sum()) * np.pi / 4.0


land0 = pre > 0
water0 = ~land0
wl, _ = ndimage.label(water0, S8)
body = wl.astype(np.int32)
hold = np.zeros((H, W), bool)
phi0 = signed_phi(land0)
px = 0.5 * (my + mx)
band = np.abs(phi0) <= (A_PEAK * (1.0 + SF3.C_FRAC) + px)
by, bx = np.nonzero(band)
shore_b = np.abs(phi0[by, bx]) < px
# the old shore pixels on each side
shL = land0 & ndimage.binary_dilation(water0, S4)
shW = water0 & ndimage.binary_dilation(land0, S4)
results = {}
variants = {"V0_core3_floor4px": (SF3, None), "V1_core3_floor8km": (SF3, 8.0), "V2_core4_floor4px": (SF4, None),
            "V3_core4_floor8km": (SF4, 8.0)}
posts = {}
for name, (core, floor) in variants.items():
    t0 = time.time()
    noise, lams = noise_field(floor)
    cap = {}
    orig = core.smoothstep

    def rec_smooth(t, _o=orig):
        r = _o(t)
        cap["w"] = np.asarray(r)
        return r
    core.smoothstep = rec_smooth
    try:
        nb, rep = core.feather(body, hold, noise, (my, mx), A_RMS, A_PEAK, log=lambda s: None)
    finally:
        core.smoothstep = orig
    land1 = nb == 0
    # map to island ids (the core keeps components 1:1)
    lb, n_ = ndimage.label(land1, S8)
    ov = np.bincount(lb[land1].ravel() * 8 + pre[land1].astype(np.int64), minlength=(n_ + 1) * 8).reshape(n_ + 1, 8)
    cid = np.argmax(ov[:, 1:], axis=1) + 1; cid[0] = 0
    post = cid[lb].astype(np.uint8); post[~land1] = 0
    posts[name] = post
    w = cap["w"]
    ws = w[shore_b]
    bins = [0.0, 1e-9, 0.25, 0.5, 0.75, 0.999999, 1.0 + 1e-9]
    hist = np.histogram(ws, bins=bins)[0] / max(ws.size, 1)
    # field RMS: unattenuated (A_peak tanh) and attenuated (w x), on the shore, before the per-key mean/offset
    nzb = noise[by, bx].astype(np.float64)
    sd = float(nzb.std()) or 1.0
    f_raw = A_PEAK * np.tanh((A_RMS * nzb / sd) / A_PEAK)
    # realized displacement at the old shore
    phi1 = signed_phi(land1)
    half = 0.5 * px
    dL = phi1[shL] + half
    dW = phi1[shW] - half
    disp = np.concatenate([dL, dW])
    moved = np.abs(disp) > 1e-6
    isl = {}
    for iid, slug in SLUG.items():
        a0 = float(((pre == iid) * area_r[:, None]).sum()); a1 = float(((post == iid) * area_r[:, None]).sum())
        isl[slug] = dict(area_pre_km2=round(a0, 1), area_post_km2=round(a1, 1), area_change_km2=round(a1 - a0, 2),
                         coast_pre_km=round(crofton(pre == iid), 1), coast_post_km=round(crofton(post == iid), 1))
        isl[slug]["coast_growth_pct"] = round(100 * (isl[slug]["coast_post_km"] / isl[slug]["coast_pre_km"] - 1), 2)
    res = dict(core=core.__name__, floor=("4 px" if floor is None else f"{floor} km"), lams_km=[round(l_, 3) for l_ in lams],
               a_rms_target_km=round(A_RMS, 3), a_peak_target_km=round(A_PEAK, 3),
               weight_on_shore=dict(px=int(ws.size), mean=round(float(ws.mean()), 4), share_below_half=round(float((ws < 0.5).mean()), 4),
                                    share_zero=round(float((ws <= 1e-9).mean()), 4), share_full=round(float((ws >= 0.999999).mean()), 4),
                                    hist_bins=["0", "(0,0.25)", "[0.25,0.5)", "[0.5,0.75)", "[0.75,1)", "1"],
                                    hist=[round(float(v), 4) for v in hist]),
               field_on_shore_km=dict(unattenuated_rms=round(float(np.sqrt(np.mean(f_raw[shore_b] ** 2))), 3),
                                      attenuated_rms=round(float(np.sqrt(np.mean((w * f_raw)[shore_b] ** 2))), 3)),
               realized_displacement_km=dict(rms_all=round(float(np.sqrt(np.mean(disp ** 2))), 3),
                                             rms_moved=round(float(np.sqrt(np.mean(disp[moved] ** 2))), 3) if moved.any() else 0.0,
                                             share_moved=round(float(moved.mean()), 4),
                                             p95_abs=round(float(np.percentile(np.abs(disp), 95)), 3),
                                             p99_abs=round(float(np.percentile(np.abs(disp), 99)), 3),
                                             max_abs=round(float(np.abs(disp).max()), 3)),
               topology=dict(ok=rep["topology_ok"], rounds=rep["rounds"], violations=[r_["violations_px"] for r_ in rep.get("rounds_log", [])],
                             extra_hold_px=rep["extra_hold_px"], hold_px=rep["hold_px"], changed_px=rep["changed_px"],
                             land_components_pre=int(ndimage.label(land0, S8)[1]), land_components_post=int(n_)),
               core_report_shore=rep["shore_attenuation"], islands=isl, runtime_s=round(time.time() - t0, 1))
    if name.startswith("V0"):
        res["reproduces_outline_run_island_post"] = bool((post == post_ref).all())
    results[name] = res
    print(name, json.dumps({k: v for k, v in res.items() if k in ("weight_on_shore", "field_on_shore_km", "realized_displacement_km", "topology")})[:900], flush=True)
    print("   islands:", {k: (v["area_change_km2"], v["coast_growth_pct"]) for k, v in isl.items()}, "repro" if name.startswith("V0") else "", res.get("reproduces_outline_run_island_post"), flush=True)
np.savez_compressed(OUT / "k40_variants.npz", pre=pre, **{k: v for k, v in posts.items()})
(OUT / "k40_feather_fix.json").write_text(json.dumps(dict(outline_run=str(RUN), frame=str(FRAME), variants=results), indent=1), encoding="utf-8")
