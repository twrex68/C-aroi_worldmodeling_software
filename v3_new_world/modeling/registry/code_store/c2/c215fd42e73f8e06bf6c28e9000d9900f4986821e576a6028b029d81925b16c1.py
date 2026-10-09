#!/usr/bin/env python3
"""c1_world_island_l8_v1.py -- the L8-EQUIVALENT hydrology of a world-island frame (Agent K, 2026-10-01; Stage H; PROPOSED for
`v3_new_world/modeling/scripts/`). The post-D producers (Stage E v3/v4, Stage F v7/v8, integrity v4/v5, routing QA v3) read
the L8 pass-2 hydrology of their sheet at `rf1/l8_routing_20260924_v16_p2d_<slug>/<slug>_l8.npz`; the world islands have
none (L8 ran on the continent sheets). This producer writes that file for a world-island slug, with the SAME keys, dtypes and
codes, from the SAME forcing and the SAME routing kernels as c1_l8_route_sheet_v16 (the p2d run):

    python c1_world_island_l8_v1.py --slug farhold_group --heights <the seam-graded Stage D surface npy> --partition <dir>
        --out rf1/l8_routing_20260924_v16_p2d_farhold_group [--freeze <climate freeze>] [--purpose experiment]

  * FORCING (v16 section 5, verbatim arithmetic): the frozen air2d T_surface_phases / elev and precip P_rate_phases /
    P_rate_annual (the p2d run's freeze climate_stage_freeze_20260924_exp_p2c_f7, purpose 'experiment'), bilinear over the
    four climate-grid corners of each land cell, the temperature lapse-corrected (6.5 K/km) from the climate cell's elevation
    to the cell's own 50-m band, the TOA phase insolation (S0 = S0_CEAROI x 1.002), cearoi_hydro_v2.bucket for 15 years
    -> runoff, AET, PET (mm per phase, summed to the year) and the peak SWE (the max over the phases: Stage E's snowline
    source, SWE >= 1,000 mm);
  * ROUTING (v16 section 3): cearoi_route_v3.priority_flood from the sea outlets (land cells touching water), receivers on
    the filled level, kahn_order, accumulate_annual (no reservoirs: the world islands carry no lake, R109 / ADQ-155's V is
    sea), destinations; Q = the accumulated runoff volume / the year (YEAR_ED x 86,400 s); river classes at
    5 / 50 / 500 / 5,000 / 50,000 m3/s; Strahler orders on Q >= 5 m3/s;
  * CODES as v16: rcv -3 not land, -1 a sea outlet, -2 terminal (none: the flood reaches every land cell), else the flat
    receiver; dest_kind 0 not land, 1 drains to the sea, 2 endorheic (none); terminal_lake / valley_lake / breached False;
    reservoir 0; water cells 0 in the float fields (v16's full()).
Declared differences from a v16 run: no ruled lakes, reservoirs, mountain breach, Riftlands or meander noise (none applies);
the phase-resolved river discharge (river_idx / river_Q_phase) is written empty (no post-D consumer reads it); the routing
runs on the given surface (the Stage D / seam-graded heights), not on heights v14.
"""
import argparse
import json
import os
import sys
import time
from datetime import date
from pathlib import Path

import numpy as np

PROJECT = Path(os.environ["CEAROI_PROJECT"]) if os.environ.get("CEAROI_PROJECT") else Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import c1_greenhouse_tunes_v1 as EBM  # noqa: E402
import cearoi_climate_loader_v1 as CL  # noqa: E402
import cearoi_hydro_v2 as H  # noqa: E402
import cearoi_route_v3 as RT  # noqa: E402
import cearoi_s12_sheet_geom_v2 as SG  # noqa: E402

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
FREEZE = RF / "climate_stage_freeze_20260924_exp_p2c_f7.json"     # the p2d run's freeze (its PROVENANCE)
LAPSE = 6.5e-3          # == v16
BAND_M = 50.0           # == v16
N_YEARS = 15            # == v16
RIVER_Q = 5.0           # == v16
CLASSES = (5.0, 50.0, 500.0, 5000.0, 50000.0)   # == v16
S0 = EBM.S0_CEAROI * 1.002                       # == v16


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--heights", required=True, help="the surface to route on (npy, the full frame)")
    ap.add_argument("--partition", required=True)
    ap.add_argument("--freeze", default=str(FREEZE))
    ap.add_argument("--purpose", default="experiment")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    t0 = time.time()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    slug = a.slug
    pdir = Path(a.partition) if Path(a.partition).exists() else RF / a.partition
    P = np.load(pdir / f"{slug}_partition.npz")
    cls, lake_id = P["cls"], P["lake_id"]
    z = np.load(a.heights).astype(np.float64)
    Hh, Ww = cls.shape
    assert z.shape == (Hh, Ww), (z.shape, cls.shape)
    land = ~np.isin(cls, (0, 1, 2, 3)) & (lake_id == 0)
    assert not ((cls == 2) | (lake_id > 0)).any(), "a world-island sheet with lakes needs v16's lake machinery"
    g = SG.sheet_geom(slug, Hh, Ww)
    dyk, dxk = (float(v) for v in g.mean_step_km())
    # ---- forcing (v16 section 5)
    t = time.time()
    A2, a2m = CL.load("air2d", purpose=a.purpose, freeze_path=a.freeze, expect_keys=["T_surface_phases", "elev", "land", "lat"])
    PR, prm = CL.load("precip", purpose=a.purpose, freeze_path=a.freeze, expect_keys=["P_rate_phases", "P_rate_annual", "lat"])
    Tc = A2["T_surface_phases"].astype(np.float32)
    Ec = A2["elev"].astype(np.float64)
    latc = A2["lat"].astype(np.float64)
    Pr = PR["P_rate_phases"].astype(np.float32)
    Pa = PR["P_rate_annual"].astype(np.float64)
    Rc, Cc = Ec.shape
    Ra_lat = H.toa_phase_mean(latc, S0)
    ly, lx = np.nonzero(land)
    npx = ly.size
    plat, plon = g.latlon(ly.astype(np.float64), lx.astype(np.float64))
    plat = np.asarray(plat, np.float64); plon = np.asarray(plon, np.float64)
    area = np.asarray(g.area_km2(ly.astype(np.float64), lx.astype(np.float64)), np.float64)
    fr = np.interp(plat, latc, np.arange(Rc)) if latc[0] < latc[-1] else np.interp(-plat, -latc, np.arange(Rc))
    fcol = (plon % 360.0) / (360.0 / Cc)
    i0 = np.clip(np.floor(fr).astype(np.int64), 0, Rc - 2); wr = np.clip(fr - i0, 0, 1)
    j0 = np.floor(fcol).astype(np.int64) % Cc; wc = fcol - np.floor(fcol); j1 = (j0 + 1) % Cc
    zp = z[ly, lx]
    band = np.floor(zp / BAND_M).astype(np.int64)
    bmin = int(band.min()); NB = int(band.max()) - bmin + 1
    corners = [(i0, j0, (1 - wr) * (1 - wc)), (i0, j1, (1 - wr) * wc), (i0 + 1, j0, wr * (1 - wc)), (i0 + 1, j1, wr * wc)]
    wat_px = np.zeros(npx, bool)
    keys = np.concatenate([((ci * Cc + cj) * NB + (band - bmin)) * 2 + wat_px.astype(np.int64) for ci, cj, _ in corners])
    uk, inv = np.unique(keys, return_inverse=True)
    wat = (uk % 2).astype(bool)
    b = (uk // 2) % NB + bmin
    cell = (uk // 2) // NB
    ci, cj = cell // Cc, cell % Cc
    zb = (b + 0.5) * BAND_M
    Pmm = (Pr[:, ci, cj].T * H.PHASE_D / 360.0).astype(np.float32).copy()
    Tb = (Tc[:, ci, cj].T - LAPSE * (zb - np.maximum(Ec[ci, cj], 0.0))[:, None]).astype(np.float32).copy()
    Ra = Ra_lat[:, ci].T.astype(np.float32).copy()
    run, aet, pet, swe, gl = H.bucket(Pmm, Tb, Ra, Pa[ci, cj], zb, wat, N_YEARS)
    inv = inv.reshape(4, npx)
    W4 = np.stack([c[2] for c in corners])

    def blend(arr):
        o = np.zeros((npx,) + arr.shape[1:], np.float32)
        for c in range(4):
            o += (W4[c][:, None] if arr.ndim == 2 else W4[c]) * arr[inv[c]]
        return o
    run_px = blend(run); P_px = blend(Pmm)
    aet_px = blend(aet).sum(1); pet_px = blend(pet).sum(1); swe_px = blend(swe).max(1)
    runoff_mm_yr = run_px.sum(1); Pyr = P_px.sum(1)
    t_force = time.time() - t
    # ---- routing (v16 section 3, without lakes / reservoirs / the Riftlands)
    t = time.time()
    outl = RT.outlets(land)
    gate = np.zeros((Hh, Ww), bool); inside = np.zeros((Hh, Ww), bool)
    zc = np.where(land, z, 0.0)
    F, parent, order, seen = RT.priority_flood(zc, land, outl, gate, inside)
    rcv = RT.receivers(F, parent, land, outl, dyk, dxk)
    unreached = int((land.ravel() & ~seen).sum())
    order2, acyc = RT.kahn_order(rcv, land.ravel())
    Nf = Hh * Ww
    flat = ly * Ww + lx
    local = np.zeros(Nf, np.float64)
    local[flat] = runoff_mm_yr.astype(np.float64) * area * 1e3          # mm/yr x km2 -> m3 per (planet) year
    res_of_exit = np.full(Nf, -1, np.int64)
    acc, _, _, _ = RT.accumulate_annual(order2, rcv, local, res_of_exit, np.zeros(0, np.int64), np.zeros(0))
    sec_year = H.YEAR_ED * 86400.0
    Qann = (acc / sec_year).astype(np.float32)
    sea_out = rcv == -1
    dest = RT.destinations(order2, rcv, sea_out)
    dest_kind = np.zeros(Nf, np.uint8)
    dest_kind[flat] = np.where(rcv[dest[flat]] == -1, 1, 2).astype(np.uint8)
    land_f = land.ravel()
    river = (Qann >= RIVER_Q) & land_f
    so = RT.strahler(order2, rcv, river)
    rclass = np.zeros(Nf, np.uint8)
    for c, th in enumerate(CLASSES, 1):
        rclass[Qann >= th] = c
    rclass[~land_f] = 0
    t_route = time.time() - t
    tot_in = float(local.sum()); out_sea = float(acc[sea_out & land_f].sum()); out_term = float(acc[(rcv == -2) & land_f].sum())

    def full(v, dt=np.float32):
        gg = np.zeros(Nf, dt); gg[flat] = v
        return gg.reshape(Hh, Ww)
    out.mkdir(parents=True)
    np.savez_compressed(out / f"{slug}_l8.npz", Q_ann_m3s=Qann.reshape(Hh, Ww), runoff_mm_yr=full(runoff_mm_yr), P_mm_yr=full(Pyr),
                        aet_mm_yr=full(aet_px), pet_mm_yr=full(pet_px), swe_peak_mm=full(swe_px),
                        rcv=rcv.astype(np.int64), dest_kind=dest_kind.reshape(Hh, Ww), reservoir=np.zeros((Hh, Ww), np.int32),
                        strahler=so.reshape(Hh, Ww), river_class=rclass.reshape(Hh, Ww), terminal_lake=np.zeros((Hh, Ww), bool),
                        river_idx=np.zeros(0, np.int64), river_Q_phase_m3s=np.zeros((0, 16), np.float32),
                        F_filled=np.where(land, F.reshape(Hh, Ww), 0.0).astype(np.float32), valley_lake=np.zeros((Hh, Ww), bool),
                        breached=np.zeros((Hh, Ww), bool))
    top = np.argsort(-Qann * land_f)[:12]
    rep = dict(producer=Path(__file__).name, date=str(date.today()), slug=slug, generation=out.name,
               authority="Stage H (R107): the post-D producers' L8 input for a world-island frame; the forcing and kernels of c1_l8_route_sheet_v16 (p2d)",
               inputs=dict(heights=str(a.heights), partition=str(pdir), freeze=str(a.freeze), purpose=a.purpose,
                           air2d=a2m.get("path") if isinstance(a2m, dict) else str(a2m), precip=prm.get("path") if isinstance(prm, dict) else str(prm)),
               params=dict(lapse=LAPSE, band_m=BAND_M, n_years=N_YEARS, river_q=RIVER_Q, classes=CLASSES, S0=S0, year_s=sec_year),
               combos=int(uk.size), land_px=int(npx),
               checks=dict(acyclic=bool(acyc), unreached_px=unreached, terminal_px=int(((rcv == -2) & land_f).sum()),
                           mass_km3=dict(runoff_in=tot_in / 1e9, sea=out_sea / 1e9, terminal=out_term / 1e9, closure=(tot_in - out_sea - out_term) / 1e9)),
               land=dict(area_km2=float(area.sum()), P_mm_yr_mean=float((Pyr * area).sum() / area.sum()), runoff_ratio=float((runoff_mm_yr * area).sum() / max((Pyr * area).sum(), 1e-9)),
                         swe_ge_1000mm_px=int((swe_px >= 1000.0).sum()), swe_ge_1000mm_min_elev_m=float(zp[swe_px >= 1000.0].min()) if (swe_px >= 1000.0).any() else None),
               rivers=dict(px_ge_5=int(river.sum()), by_class={str(c): int((rclass == c).sum()) for c in range(1, 6)},
                           top=[dict(q_m3s=round(float(Qann[i]), 1), yx=[int(i // Ww), int(i % Ww)]) for i in top]),
               declared="no lakes / reservoirs / mountain breach / Riftlands / meander noise; river_idx and river_Q_phase_m3s empty; routed on the given surface",
               seconds=dict(forcing=round(t_force, 1), routing=round(t_route, 1), total=round(time.time() - t0, 1)))
    (out / f"{slug}_l8_report.json").write_text(json.dumps(rep, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)), encoding="utf-8")
    print(json.dumps({k: rep[k] for k in ("combos", "land_px", "checks", "land", "seconds")}, default=str))
    if not acyc or unreached:
        raise SystemExit("REFUSED: the routing is not acyclic or leaves land unreached")


if __name__ == "__main__":
    main()
