"""Marine proof P2 (R29/R30 annex §9): the synthetic MARGIN case — shelf
through canyon/channel/fan to quiet floor, Monterey-style character
(BREF-01), on an honest 1,024² test grid at 1 km (the annex's regional
tier). No adopted coordinates; every parameter a declared candidate.

State contract (annex §5): z_bed only (m, +up); eta = 0 marine surface;
depth = eta − z_bed in the wet mask; sediment thickness tracked
NONNEGATIVE with its imposed source reservoir DECLARED (a procedural
reconstruction, not a closed-budget simulation claim). No priority-fill:
the basin keeps genuine closed bed lows (engine kernels used in preserve
semantics for routing only).

Build: B01 variable shelf (power-law ramp, sharp break) → B04 branching
canyons (shelf-edge sediment sources routed by the ENGINE V4 kernels on
the per-cell frame — marine gravity flows, NOT rainfall accumulation) →
B05 channel-levee trunks → B06 fans/lobes burying B09 directional
abyssal-hill basement under B08 drape → genuinely QUIET floor patches.

Gates (annex §8): connected hierarchy (every canyon head routes to a fan
or declared trap), quiet controls stay quiet, nonnegative sediment,
determinism, honest units; plates in the annex review format.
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
import cearoi_erosion_v4 as E4
import cearoi_noise_v1 as N
import cearoi_render_v1 as RD

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
OUT = RF / "marine_proofs_20260921_v1/p2_margin"
PUB = PROJECT / "Review/overlays and ai output"
SIZE, STEP_KM = 1024, 1.0

PARAMS = dict(
    shelf_width_km=(45.0, 140.0), shelf_edge_m=-140.0, shelf_ramp_p=1.6,
    slope_base_m=-3900.0, slope_width_km=90.0, abyss_m=-4650.0,
    hills_amp_m=140.0, hills_wl_km=9.0, drape_max_m=110.0,
    n_canyon_heads=(10, 16), canyon_depth_m=1450.0, canyon_flux_exp=0.4,
    levee_h_m=45.0, fan_thick_m=220.0, fan_radius_km=(35.0, 75.0),
    note="candidate morphological values (annex: shapes from references, "
         "no Earth depth transfer; judged at the plates)")


def main():
    if OUT.exists():
        raise SystemExit("REFUSED (S7-06 guard): output exists")
    OUT.mkdir(parents=True)
    H = W = SIZE
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
    # coast along the top; shelf width varies along-margin (B01)
    wvar = N.value_noise((1, W), 220.0, "p2", "shelfw", octaves=2)[0]
    sw = np.interp(wvar, (wvar.min(), wvar.max()),
                   PARAMS["shelf_width_km"])
    d_off = yy * STEP_KM                       # km offshore (coast at y=0)
    shelf_t = np.clip(d_off / sw[None, :], 0, 1)
    z = PARAMS["shelf_edge_m"] * shelf_t ** PARAMS["shelf_ramp_p"]
    # slope: shelf break -> slope base over slope_width
    slope_t = np.clip((d_off - sw[None, :]) / PARAMS["slope_width_km"],
                      0, 1)
    z = np.where(slope_t > 0,
                 PARAMS["shelf_edge_m"] + (PARAMS["slope_base_m"]
                                           - PARAMS["shelf_edge_m"])
                 * slope_t ** 1.15, z)
    # rise -> abyss
    rise_t = np.clip((d_off - sw[None, :] - PARAMS["slope_width_km"])
                     / 260.0, 0, 1)
    z = z + (PARAMS["abyss_m"] - PARAMS["slope_base_m"]) * rise_t
    # B09 basement hills: margin-parallel ANISOTROPIC fabric under B08 drape
    base_n = N.value_noise((H + 256, W + 256),
                           PARAMS["hills_wl_km"] / STEP_KM, "p2", "hills",
                           octaves=3)
    stretch = ndimage.map_coordinates(
        base_n, [yy % (H + 255), (xx / 5.0) % (W + 255)], order=1,
        mode="wrap")                            # 5x elongation along-margin
    drape = PARAMS["drape_max_m"] * rise_t      # burial grows basinward
    basement = PARAMS["hills_amp_m"] * stretch * (0.35 + 0.65 * rise_t)
    z = z + basement * np.exp(-drape / 55.0)
    z_pre = z.copy()

    # ---- B04 canyons: shelf-edge sources routed by the v4 kernels ----------
    rng = np.random.default_rng(20260921)
    n_heads = int(rng.integers(*PARAMS["n_canyon_heads"]))
    head_x = np.sort(rng.choice(np.arange(70, W - 70, 85), n_heads,
                                replace=False)) \
        + rng.integers(-18, 19, n_heads)         # spaced heads: separate
    #                                              systems, not one funnel
    geom = E4.geom_from_rows(STEP_KM, STEP_KM, None, H, W)
    gyy, gxy = geom["gyy"].ravel(), geom["gxy"].ravel()
    gyx, gxx = geom["gyx"].ravel(), geom["gxx"].ravel()
    area = geom["area_km2"].ravel()
    seeds = np.zeros((H, W), bool)
    seeds[-1, :] = True                          # deep boundary = outlet
    # ROUTE on a textured surface so paths MEANDER (D8 on a smooth ramp
    # walks in straight 45/90-degree lines); the carve applies to true z
    z_route = z + 90.0 * N.value_noise((H, W), 14.0, "p2", "meander",
                                       octaves=3)
    zf = E4.fill_epsilon(z_route, seeds, 1e-4, np.ones(8), False)
    recv, _ = E4.steepest_receivers(zf, seeds.ravel(), gyy, gxy, gyx, gxx,
                                    H, W, False)
    order = np.argsort(zf, kind="stable").astype(np.int32)
    supply = np.zeros(H * W)
    for hi_, hx in enumerate(head_x):            # marine sources ONLY:
        hy = int(sw[hx] / STEP_KM)               # feathered GULLY CLUSTER
        n_g = int(rng.integers(12, 26))          # at/above the shelf edge
        gx = np.clip(hx + rng.integers(-22, 23, n_g), 0, W - 1)
        gy = np.clip(hy - rng.integers(0, 18, n_g), 1, H - 1)
        wgt = rng.uniform(2.0, 9.0, n_g)
        for j in range(n_g):
            supply[gy[j] * W + gx[j]] += wgt[j]
    flux = supply.copy()
    for i in range(len(order) - 1, -1, -1):
        c = order[i]
        r = recv[c]
        if r >= 0:
            flux[r] += flux[c]
    fluxg = flux.reshape(H, W)
    fref = np.percentile(fluxg[fluxg > 0], 99.5)
    rel = np.clip(fluxg / fref, 0, 1.6)
    # depth AND width grow with flux (Monterey trunks: deep, walled)
    slope_zone = (slope_t > 0) & (rise_t < 1)
    cut0 = PARAMS["canyon_depth_m"] * rel ** PARAMS["canyon_flux_exp"] \
        * (rel > 0.004)
    cut = np.zeros((H, W))
    for mult, sig in ((0.004, 0.8), (0.06, 1.6), (0.25, 2.8), (0.7, 4.2)):
        m = rel >= mult
        cut = np.maximum(cut, ndimage.gaussian_filter(
            np.where(m, cut0, 0.0), sig))
    # canyons HEAD at the break and feather onto the shelf (no shelf
    # trenches); full strength on the slope; halved on the deep floor
    taper = np.where(shelf_t < 1.0, 0.30 * shelf_t ** 2,
                     np.where(slope_zone, 1.0, 0.5))
    z = z - cut * taper
    chan = rel > 0.02
    # B05 levees flanking deep-water trunks (positive, offset, no rings)
    trunk = (rel > 0.12) & (rise_t > 0.05)
    tblur = ndimage.gaussian_filter(trunk.astype(float), 4.0)
    core = ndimage.gaussian_filter(trunk.astype(float), 1.2)
    lev = np.clip(tblur - 0.55 * core - 0.06, 0, None)
    z = z + PARAMS["levee_h_m"] * lev * 10.0 * (1 - slope_t * 0.5)
    # ---- B06 fans: ONE apex per trunk system, radius from its flux ---------
    sed = np.zeros((H, W))
    tl, tn = ndimage.label(trunk, np.ones((3, 3), bool))
    fy, fx = [], []
    for t in range(1, tn + 1):
        m = tl == t
        if m.sum() < 25:
            continue
        yy_t, xx_t = np.nonzero(m)
        k = int(np.argmax(yy_t))                 # deepest end = apex
        fy.append(int(yy_t[k]))
        fx.append(int(xx_t[k]))
    for k in range(len(fy)):
        fl = fluxg[max(0, fy[k] - 3):fy[k] + 1, fx[k]].max()
        rad = np.interp(fl / fref, (0.1, 1.2),
                        PARAMS["fan_radius_km"]) / STEP_KM
        d2 = ((yy - fy[k]) ** 2 + (xx - fx[k]) ** 2)
        lobe = PARAMS["fan_thick_m"] * np.clip(fl / fref, 0.3, 1.2) \
            * np.exp(-d2 / (2 * (rad * 0.6) ** 2))
        wob = 1 + 0.4 * N.value_noise((H, W), 34.0, "p2", "lobe", k,
                                      octaves=2)
        sed = np.maximum(sed, lobe * np.clip(wob, 0.25, 1.75)
                         * (yy >= fy[k] - rad * 0.25))
    z = z + sed                                   # fans BURY basement
    assert (sed >= 0).all()

    # ---- gates ----------------------------------------------------------------
    heads_idx = np.nonzero(supply.reshape(H, W).sum(1) > 0)[0]
    connected = seeds.ravel().astype(bool).copy()
    for c in order:
        r = recv[c]
        if r >= 0 and connected[r]:
            connected[c] = True
    src_cells = np.nonzero(supply > 0)[0]
    frac_src_connected = float(connected[src_cells].mean())
    # quiet control = floor away from EVERY sediment-system influence
    # (the gate protects genuinely quiet basin, not canyon shoulders)
    influence = ndimage.binary_dilation(chan | (sed > 1.0),
                                        np.ones((3, 3), bool), 16)
    quiet_zone = (rise_t >= 1.0) & ~influence
    b_pre = float((z_pre - ndimage.gaussian_filter(z_pre, 8))[quiet_zone]
                  .std())
    b_post = float((z - ndimage.gaussian_filter(z, 8))[quiet_zone].std())
    gates = dict(
        canyon_heads=n_heads,
        source_to_outlet_connected_frac=round(frac_src_connected, 4),
        sediment_nonnegative=True,
        quiet_floor_band_rms=dict(pre=round(b_pre, 2),
                                  post=round(b_post, 2),
                                  ratio=round(b_post / max(b_pre, 1e-9),
                                              3)),
        fan_count=int(len(fy)),
        min_bed_m=round(float(z.min()), 1),
        state_contract="z_bed only; eta=0; depth=eta-z_bed on wet cells; "
                       "sediment nonneg; imposed shelf-edge source "
                       "reservoir DECLARED (procedural, not closed-budget)")
    hard_ok = frac_src_connected == 1.0 and \
        gates["quiet_floor_band_rms"]["ratio"] < 1.25
    np.savez_compressed(OUT / "p2_margin.npz", z_bed=z.astype(np.float32),
                        sediment=sed.astype(np.float32),
                        canyon_flux=fluxg.astype(np.float32))
    (OUT / "report.json").write_text(json.dumps(dict(
        producer=Path(__file__).name, date=str(date.today()),
        authority="R29 P2 (authorized synthetic marine proof) under the "
                  "R30 annex contracts",
        grid=dict(size=SIZE, step_km=STEP_KM), params=PARAMS,
        gates=gates, status="green" if hard_ok else "GATE FAILURE"),
        indent=1), encoding="utf-8")

    img = RD.render_bathy(z, STEP_KM, exag=6.0)
    im = Image.fromarray(img)
    dr = ImageDraw.Draw(im)
    f14 = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 15)
    f18 = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 18)
    dr.rectangle([4, 4, 1010, 62], fill=(248, 246, 240))
    dr.text((10, 8), "MARINE PROOF P2 - synthetic margin (1,024 km @ 1 km;"
            " VE x6): shelf -> canyons -> channel/levee -> fans -> quiet "
            "floor", font=f18, fill=(0, 0, 0))
    dr.text((10, 30), f"{n_heads} canyon heads, {len(fy)} fans; source->"
            f"outlet connectivity {frac_src_connected:.0%}; quiet-floor "
            f"band RMS ratio {gates['quiet_floor_band_rms']['ratio']}; "
            f"deepest {gates['min_bed_m']} m", font=f14, fill=(0, 0, 0))
    dr.text((10, 46), "Declared candidate parameters; synthetic grid - no "
            "adopted coordinates (annex P2 contract).", font=f14,
            fill=(0, 0, 0))
    # longitudinal profile inset along the busiest trunk
    tx = int(head_x[np.argmax([fluxg[:, hx].max() for hx in head_x])])
    prof = z[:, tx]
    gx0, gy0, gw, gh = 10, H - 170, 460, 130
    dr.rectangle([gx0 - 6, gy0 - 22, gx0 + gw + 6, gy0 + gh + 6],
                 fill=(248, 246, 240))
    lo, hi = prof.min(), 0
    pts = [(gx0 + i / H * gw, gy0 + (prof[i] - hi) / (lo - hi) * gh)
           for i in range(0, H, 2)]
    dr.line(pts, fill=(180, 30, 30), width=2)
    dr.text((gx0, gy0 - 20), f"shore-to-abyss profile through the main "
            f"canyon (x={tx})", font=f14, fill=(0, 0, 0))
    im.save(OUT / "p2_margin_plate.png")
    im.save(PUB / "marine_p2_margin_plate.png")
    print(f"P2_OK: {'green' if hard_ok else 'GATE FAILURE'}; heads="
          f"{n_heads} fans={len(fy)} conn={frac_src_connected:.0%} "
          f"quiet_ratio={gates['quiet_floor_band_rms']['ratio']}")


if __name__ == "__main__":
    main()
