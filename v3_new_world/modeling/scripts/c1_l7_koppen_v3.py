#!/usr/bin/env python3
"""
c1_l7_koppen_v3.py  --  (v3 = v2 + --freeze/--purpose, logic unchanged)  --  S10 step 9: L7 Koppen on the R51-2 calendar basis.

v2 = v1 + --l6 / --tag arguments (so each L6 variant is classified without editing v1).
Classification logic unchanged.

PORTED (S3a) -- legacy l7_koppen.py (v23/v24/v26): Earth-standard thresholds, unchanged
(they are calibrated on VEGETATION); the piecewise summer-fraction aridity rule (+280/+140/+0
at 70%/30%); the two basis corrections of v24 (aridity is a RATE; month counts are DURATIONS);
T from the lapse-applied surface air field.

THE CALENDAR, FIXED (audit F11, R51-2)
--------------------------------------
The legacy resampled 12 phases onto round(620/30) = 21 "30-day" months, which sum to 630 days
(+1.61%) and split the year 10/11. Here:
  * the model state is the 16 phases of 38.75 Ed from perihelion (air2d, L6);
  * the classification windows are TWENTY 30-Ed windows plus ONE 20-Ed remainder = 620.0 Ed;
  * each window value is the exact time-mean of the piecewise-linear (cyclic) interpolation
    of the 16 phase values over that window -- a 21 x 16 weight matrix, rows summing to 1;
  * monthly tests (the 60/40 mm dry-month tests, the 3x/10x ratios) use 30-DAY-EQUIVALENT
    totals, so the 20-Ed remainder is compared on the same footing (x 30/20 of its total);
  * duration tests count DAYS: the remainder weighs 20/30 of a month. "4 months >= 10 C" is
    120 days;
  * the summer half-year is exactly 8 of the 16 phases (310 Ed), the contiguous 8 with the
    highest mean T, per cell; a window is 'summer' if its centre falls inside it;
  * the annual aridity test uses P per 365.25 Ed against 20 T + (280/140/0): Koppen's annual
    threshold is an Earth-year PET proxy.
The windows begin at perihelion; the classification is re-run with a 15-Ed offset and the
change reported, so the window alignment is shown not to matter (or shown to matter).

FRESHWATER is excluded (audit F11): class fractions weight each land cell by its DRY area,
AR x (1 - f_lake), and cells more than half lake are not classified.

Run:  python c1_l7_koppen_v1.py
"""

import argparse
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np

import cearoi_climate_loader_v1 as CL
import c1_ocean_north_read_v1 as NR
import cearoi_metric_v1 as M

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"

N_PHASE, PHASE_ED, YEAR_ED = 16, 38.75, 620.0
DUR = np.array([30.0] * 20 + [20.0])
T_TROP, T_CD, T_GROW, T_HOT, T_SEV = 18.0, -3.0, 10.0, 22.0, -38.0
GROW_DAYS_B = 120.0
LEGACY_V26 = {"A": 16.8, "B": 45.3, "C": 19.1, "D": 7.6, "E": 11.2}
CANON_OLD = {"A": 24.4, "B": 41.8, "C": 17.4, "D": 5.6, "E": 10.8}
NAMES = {0: "Alturasia", 1: "Arisca-Ulthwain", 2: "Ela Tarem", 3: "Kal Torith", 4: "Kal Ushar",
         5: "Karas Guran", 6: "Kethara", 7: "L/P", 8: "Maris", 9: "Sironia", 10: "Polnaria",
         254: "world islands"}


class Tee:
    def __init__(self, path):
        self.f = open(path, "w", encoding="utf-8"); self.o = sys.stdout

    def write(self, s):
        self.o.write(s); self.f.write(s); self.f.flush()

    def flush(self):
        self.o.flush(); self.f.flush()


def window_weights(offset_ed=0.0, nfine=6200):
    """21 x 16: exact time-means of the cyclic piecewise-linear interpolation."""
    t = (np.arange(nfine) + 0.5) * YEAR_ED / nfine                  # fine time, Ed from perihelion
    tc = (np.arange(N_PHASE) + 0.5) * PHASE_ED                      # phase centres
    Wf = np.zeros((nfine, N_PHASE))
    for n, tt in enumerate(t):
        x = (tt - tc[0]) / PHASE_ED
        i0 = int(np.floor(x)) % N_PHASE; fr = x - np.floor(x)
        Wf[n, i0] += 1 - fr; Wf[n, (i0 + 1) % N_PHASE] += fr
    edges = offset_ed + np.concatenate([[0], np.cumsum(DUR)])
    Ww = np.zeros((len(DUR), N_PHASE)); centres = []
    for w in range(len(DUR)):
        a, b = edges[w], edges[w + 1]
        tm = (t - a) % YEAR_ED
        m = tm < (b - a)
        Ww[w] = Wf[m].mean(0)
        centres.append(((a + b) / 2) % YEAR_ED)
    return Ww, np.array(centres)


def classify(Tw, Pw30, P_ann_yr, T_ann, summer_w, land_c, Tph):
    """Earth-standard Koppen. Tw, Pw30: (21, H, W) window T and 30-day-equivalent P."""
    T_cold, T_warm = Tw.min(0), Tw.max(0)
    grow_days = (DUR[:, None, None] * (Tw >= T_GROW)).sum(0)
    # summer precipitation fraction on the exact half-year (8 phases)
    tot = (Pw30 * (DUR / 30.0)[:, None, None]).sum(0)
    psum = (Pw30 * (DUR / 30.0)[:, None, None] * summer_w).sum(0)
    f_sum = psum / np.maximum(tot, 1e-9)
    Pth = 20.0 * T_ann + np.where(f_sum >= 0.7, 280.0, np.where(f_sum >= 0.3, 140.0, 0.0))
    big, small = 1e9, -1e9
    hi_s = np.where(summer_w, Pw30, small).max(0); lo_s = np.where(summer_w, Pw30, big).min(0)
    hi_w = np.where(~summer_w, Pw30, small).max(0); lo_w = np.where(~summer_w, Pw30, big).min(0)
    hi = np.maximum(hi_s, hi_w)
    arid = P_ann_yr < Pth
    polar = T_warm < T_GROW
    trop = (T_cold >= T_TROP) & ~arid & ~polar
    temp = (T_cold >= T_CD) & (T_cold < T_TROP) & (T_warm >= T_GROW) & ~arid
    cont = (T_cold < T_CD) & (T_warm >= T_GROW) & ~arid
    LEG = {}
    code = np.zeros(T_ann.shape, np.int16)

    def put(name, mask):
        if name not in LEG:
            LEG[name] = len(LEG) + 1
        code[mask & land_c & (code == 0)] = LEG[name]
    put("Af", trop & (lo_s >= 60) & (lo_w >= 60))
    put("Am", trop & (np.minimum(lo_s, lo_w) >= (100 - P_ann_yr / 25.0)))
    put("Aw", trop)
    desert = arid & (P_ann_yr < Pth / 2.0)
    put("BWh", desert & (T_ann >= T_TROP)); put("BWk", desert & (T_ann < T_TROP))
    put("BSh", arid & ~polar & (T_ann >= T_TROP)); put("BSk", arid & ~polar)
    dry_sum = (lo_s < 40) & (hi_w > 3 * np.maximum(lo_s, 1e-9))
    dry_win = (lo_w < np.maximum(hi / 10.0, 1e-9)) & (hi > 10 * np.maximum(lo_w, 1e-9))
    for base, sel in (("C", temp), ("D", cont)):
        for second, smask in (("s", dry_sum), ("w", dry_win & ~dry_sum), ("f", ~dry_sum & ~dry_win)):
            m0 = sel & smask
            put(base + second + "a", m0 & (T_warm >= T_HOT))
            put(base + second + "b", m0 & (T_warm < T_HOT) & (grow_days >= GROW_DAYS_B))
            if base == "D":
                put(base + second + "d", m0 & (grow_days < GROW_DAYS_B) & (T_cold < T_SEV))
            put(base + second + "c", m0)
    put("ET", polar & (T_warm >= 0.0)); put("EF", polar)
    return code, LEG, dict(T_cold=T_cold, T_warm=T_warm, grow_days=grow_days, f_sum=f_sum, Pth=Pth)


def main():
    global L6
    ap = argparse.ArgumentParser()
    ap.add_argument("--l6", required=True, help="L6 generation directory name")
    ap.add_argument("--tag", required=True)
    ap.add_argument("--freeze", default=None)
    ap.add_argument("--purpose", default="solve", choices=["solve", "experiment"])
    a = ap.parse_args()
    FZ = Path(a.freeze) if a.freeze else None
    L6 = RF / a.l6
    GEN = RF / f"l7_koppen_20260922_v3_{a.tag}"
    if GEN.exists():
        raise SystemExit("REFUSED (S7-06 guard): generation exists")
    GEN.mkdir(parents=True)
    sys.stdout = Tee(GEN / "run.log")
    print("=" * 78)
    print("L7 KOPPEN v1 -- R51-2 calendar: 20 x 30 Ed + 20 Ed, from 16 model phases")
    print("=" * 78)
    A2, a2m = CL.load("air2d", purpose=a.purpose, freeze_path=FZ, expect_keys=["T_surface_phases", "land", "lat"])
    l6 = np.load(L6 / "l6_precip_v1.npz")
    l6rep = json.loads((L6 / "report.json").read_text(encoding="utf-8"))
    print(f"  air2d {a2m['version']} [{a2m['status']}];  L6 {L6.name} (produced this session, "
          f"not yet frozen: it is this step's own input)")
    Tph = A2["T_surface_phases"].astype(np.float64)
    Pph = l6["P_rate_phases"].astype(np.float64)        # mm / 360 Ed
    land, LAT = A2["land"], A2["lat"]
    f_lake = l6["f_lake"].astype(np.float64)
    MR, MC = land.shape
    R_M = M.RADIUS_KM * 1000.0
    ca = (R_M ** 2) * np.radians(360.0 / MC) * np.abs(
        np.sin(np.radians(LAT + 90.0 / MR)) - np.sin(np.radians(LAT - 90.0 / MR)))
    AR = np.repeat(ca[:, None], MC, 1)
    land_c = land & (f_lake < 0.5) & (np.abs(LAT) < 89.9)[:, None]
    WDRY = np.where(land_c, AR * (1 - f_lake), 0.0)
    own = NR.owner_on_solver_grid(MR, MC)

    # exact half-year: the contiguous 8 phases with the highest mean T
    ext = np.concatenate([Tph, Tph[:8]], 0)
    hm = np.stack([ext[s:s + 8].mean(0) for s in range(N_PHASE)])
    start = hm.argmax(0)
    in_sum_phase = np.zeros((N_PHASE, MR, MC), bool)
    for s in range(N_PHASE):
        m = start == s
        for k in range(8):
            in_sum_phase[(s + k) % N_PHASE] |= m

    def run(offset):
        Ww, centres = window_weights(offset)
        assert np.allclose(Ww.sum(1), 1.0)
        Tw = np.tensordot(Ww, Tph, axes=(1, 0))
        Pw_rate = np.tensordot(Ww, Pph, axes=(1, 0))
        Pw30 = Pw_rate * 30.0 / 360.0                   # 30-day-equivalent totals, mm
        cph = ((centres / PHASE_ED) - 0.5).round().astype(int) % N_PHASE
        summer_w = in_sum_phase[cph]
        P_ann_yr = Pph.mean(0) * 365.25 / 360.0
        T_ann = Tph.mean(0)
        return classify(Tw, Pw30, P_ann_yr, T_ann, summer_w, land_c, Tph) + (Tw, Pw30)

    code, LEG, aux, Tw, Pw30 = run(0.0)
    code15, LEG15, _, _, _ = run(15.0)
    inv = {v: k for k, v in LEG.items()}
    inv15 = {v: k for k, v in LEG15.items()}
    TOT = WDRY.sum()
    frac = lambda m: 100.0 * float((WDRY * m).sum() / TOT)
    cls = {k: frac(code == v) for k, v in LEG.items()}
    main_ = {c: sum(v for k, v in cls.items() if k[0] == c) for c in "ABCDE"}
    names = np.vectorize(lambda x: inv.get(int(x), "-"))(code)
    names15 = np.vectorize(lambda x: inv15.get(int(x), "-"))(code15)
    agree_main = frac((np.char.ljust(names.astype(str), 1).astype("<U1") ==
                       np.char.ljust(names15.astype(str), 1).astype("<U1")) & land_c)
    agree_full = frac((names == names15) & land_c)

    print(f"\n  windows: {len(DUR)} ({DUR.sum():.0f} Ed; remainder 20 Ed weighted 2/3 in duration tests)")
    print(f"  window-alignment sensitivity (+15 Ed offset): main class agrees on {agree_main:.1f}% of land, "
          f"full class on {agree_full:.1f}%")
    print("\n  MAIN CLASSES, % of dry land area (freshwater excluded):")
    print(f"    {'':6s}{'new map':>9}{'legacy v26':>12}{'old canon':>11}")
    for c in "ABCDE":
        print(f"    {c:6s}{main_[c]:>9.1f}{LEGACY_V26[c]:>12.1f}{CANON_OLD[c]:>11.1f}")
    g = lambda ks: sum(cls.get(k, 0.0) for k in ks)
    groups = {"true desert BW": g(["BWh", "BWk"]), "  BWh (hot)": g(["BWh"]), "  BWk (cold)": g(["BWk"]),
              "steppe BS": g(["BSh", "BSk"]), "tropical rainforest/monsoon Af+Am": g(["Af", "Am"]),
              "savanna Aw": g(["Aw"]), "humid subtropical Cfa+Cwa": g(["Cfa", "Cwa"]),
              "mediterranean Csa+Csb": g(["Csa", "Csb"]),
              "oceanic Cfb+Cfc+Cwb+Cwc": g(["Cfb", "Cfc", "Cwb", "Cwc"]),
              "mild continental Dfa/Dfb/Dwa/Dwb/Dsa/Dsb": g(["Dfa", "Dfb", "Dwa", "Dwb", "Dsa", "Dsb"]),
              "subarctic Dfc/Dfd/Dwc/Dwd/Dsc/Dsd": g(["Dfc", "Dfd", "Dwc", "Dwd", "Dsc", "Dsd"]),
              "tundra/ice ET+EF": g(["ET", "EF"])}
    print("\n  GROUPS:")
    for k, v in groups.items():
        print(f"    {k:40s}{v:6.1f}%")
    bw = groups["true desert BW"]
    print(f"\n  R14 DESIGN GOAL: true desert 0.5-3% of land  ->  {bw:.1f}%  "
          f"({'INSIDE' if 0.5 <= bw <= 3 else 'OUTSIDE'})")
    print("\n  every class >= 0.1%:")
    for k, v in sorted(cls.items(), key=lambda x: -x[1]):
        if v >= 0.1:
            print(f"    {k:5s}{v:6.2f}%")

    print("\n  BY CONTINENT (% of that continent's dry land):")
    print(f"    {'':16s}{'share':>6}" + "".join(f"{c:>6}" for c in "ABCDE") + f"{'BW':>6}{'BS':>6}")
    per = {}
    for code_o, nm in NAMES.items():
        m = land_c & (own == code_o)
        tot_o = float(WDRY[m].sum())
        if tot_o <= 0:
            continue
        f_o = lambda mm: 100.0 * float(WDRY[m & mm].sum() / tot_o)
        row = {c: sum(f_o(code == v) for k, v in LEG.items() if k[0] == c) for c in "ABCDE"}
        row["BW"] = f_o(np.isin(code, [LEG.get("BWh", -1), LEG.get("BWk", -1)]))
        row["BS"] = f_o(np.isin(code, [LEG.get("BSh", -1), LEG.get("BSk", -1)]))
        row["share"] = 100.0 * tot_o / TOT
        per[nm] = row
        print(f"    {nm:16s}{row['share']:>6.1f}" + "".join(f"{row[c]:>6.1f}" for c in "ABCDE")
              + f"{row['BW']:>6.1f}{row['BS']:>6.1f}")

    # LP north and the shields
    lpn = land_c & (own == 7) & (LAT >= 55)[:, None]
    lp_cls = {k: 100.0 * float(WDRY[lpn & (code == v)].sum() / WDRY[lpn].sum()) for k, v in LEG.items()}
    print("\n  L/P NORTH (>= 55N):  " + "  ".join(f"{k} {v:.1f}%" for k, v in
                                            sorted(lp_cls.items(), key=lambda x: -x[1]) if v >= 1))

    np.savez_compressed(GEN / "l7_koppen_v1.npz", code=code, legend=np.array(json.dumps(LEG)),
                        code_offset15=code15, legend_offset15=np.array(json.dumps(LEG15)),
                        T_windows=Tw.astype(np.float32), P30_windows=Pw30.astype(np.float32),
                        window_days=DUR, T_cold=aux["T_cold"].astype(np.float32),
                        T_warm=aux["T_warm"].astype(np.float32),
                        grow_days=aux["grow_days"].astype(np.float32),
                        summer_fraction=aux["f_sum"].astype(np.float32),
                        P_threshold=aux["Pth"].astype(np.float32), land_classified=land_c,
                        dry_area_weight=WDRY.astype(np.float32), lat=LAT)
    (GEN / "report.json").write_text(json.dumps(dict(
        producer="c1_l7_koppen_v2.py", tag=a.tag, date=str(date.today()), baseline="R69",
        inputs=dict(air2d=a2m["version"], l6=L6.name, l6_units_test=l6rep.get("units_test")),
        calendar=dict(windows=len(DUR), days=list(DUR), origin="perihelion",
                      alignment_sensitivity_offset15=dict(main_agree_pct=agree_main,
                                                          full_agree_pct=agree_full)),
        main_classes=main_, legacy_v26=LEGACY_V26, old_canon=CANON_OLD, groups=groups,
        R14_BW_goal=[0.5, 3.0], BW=bw, classes=cls, by_continent=per, LP_north=lp_cls,
        input_graph=CL.provenance(FZ)), indent=1, default=float), encoding="utf-8")
    print(f"\nwrote {GEN.name}/  (run.log inside)")


if __name__ == "__main__":
    main()
